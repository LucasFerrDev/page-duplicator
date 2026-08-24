#!/usr/bin/env python3
import argparse
import hashlib
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.request import Request, urlopen


USER_AGENT = "Mozilla/5.0 (compatible; CopilotCLI/1.0)"


class CloneCancelled(Exception):
    """Raised when a running clone operation is cancelled by the caller."""


class AssetParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.base_href = None
        self.asset_urls = []
        self.srcsets = []

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        if tag == "base" and not self.base_href:
            href = attrs_dict.get("href")
            if href:
                self.base_href = href

        if tag == "link":
            rel = attrs_dict.get("rel", "")
            rel_tokens = {item.strip().lower() for item in rel.split()} if rel else set()
            allowed = {
                "stylesheet",
                "icon",
                "shortcut",
                "apple-touch-icon",
                "preload",
                "modulepreload",
            }
            if not (rel_tokens & allowed):
                return

        if tag in {
            "link",
            "script",
            "img",
            "source",
            "video",
            "audio",
            "track",
            "embed",
            "iframe",
        }:
            for attr in ("src", "href", "poster", "data-src", "data-href"):
                value = attrs_dict.get(attr)
                if value:
                    self.asset_urls.append(value)
            srcset = attrs_dict.get("srcset")
            if srcset:
                self.srcsets.append(srcset)


def decode_bytes(data, content_type):
    encoding = None
    if content_type and "charset=" in content_type:
        encoding = content_type.split("charset=")[-1].split(";")[0].strip()
    for candidate in (encoding, "utf-8", "latin-1"):
        if not candidate:
            continue
        try:
            return data.decode(candidate)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def fetch(url, timeout=30):
    request = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(request, timeout=timeout) as response:
        content_type = response.headers.get("Content-Type", "")
        final_url = response.geturl()
        data = response.read()
    return data, final_url, content_type


def normalize_url(raw_url, base_url):
    raw_url = raw_url.strip()
    if not raw_url:
        return None
    if raw_url.startswith(("data:", "mailto:", "tel:", "javascript:")):
        return None
    if raw_url.startswith("#"):
        return None
    abs_url = urljoin(base_url, raw_url)
    abs_url, _ = urldefrag(abs_url)
    parsed = urlparse(abs_url)
    if parsed.scheme not in ("http", "https"):
        return None
    return abs_url


def local_path_for_url(abs_url, base_netloc):
    parsed = urlparse(abs_url)
    path = parsed.path or "/"
    if path.endswith("/"):
        path = f"{path}index.html"
    if parsed.query:
        root, ext = os.path.splitext(path)
        digest = hashlib.sha1(parsed.query.encode("utf-8")).hexdigest()[:10]
        path = f"{root}__q{digest}{ext}"
    path = path.lstrip("/")
    if parsed.netloc and parsed.netloc != base_netloc:
        path = os.path.join("_external", parsed.netloc, path)
    return path or "index.html"


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def write_bytes(path, data):
    ensure_dir(os.path.dirname(path))
    with open(path, "wb") as handle:
        handle.write(data)


def parse_srcset(value):
    parts = [p.strip() for p in value.split(",") if p.strip()]
    entries = []
    for part in parts:
        tokens = part.split()
        if not tokens:
            continue
        url = tokens[0]
        descriptor = " ".join(tokens[1:])
        entries.append((url, descriptor))
    return entries


def update_html(html_text, url_replacements):
    attr_re = re.compile(
        r'(?P<attr>src|href|poster|data-src|data-href)\s*=\s*["\'](?P<url>[^"\']+)["\']',
        re.IGNORECASE,
    )
    srcset_re = re.compile(
        r'srcset\s*=\s*["\'](?P<value>[^"\']+)["\']',
        re.IGNORECASE,
    )

    def repl_attr(match):
        url = match.group("url")
        replacement = url_replacements.get(url)
        if not replacement:
            return match.group(0)
        return match.group(0).replace(url, replacement)

    def repl_srcset(match):
        value = match.group("value")
        entries = parse_srcset(value)
        new_entries = []
        for url, descriptor in entries:
            new_url = url_replacements.get(url, url)
            if descriptor:
                new_entries.append(f"{new_url} {descriptor}")
            else:
                new_entries.append(new_url)
        return match.group(0).replace(value, ", ".join(new_entries))

    html_text = attr_re.sub(repl_attr, html_text)
    html_text = srcset_re.sub(repl_srcset, html_text)
    return html_text


def is_css_asset(data, asset_type, final_url, local_path):
    if "text/css" in asset_type:
        return True
    if urlparse(final_url).path.endswith(".css") or local_path.endswith(".css"):
        return True
    sample = decode_bytes(data[:1000], asset_type or "text/plain").lower()
    if "<html" in sample or "<!doctype" in sample:
        return False
    if "@font-face" in sample or "@import" in sample:
        return True
    return False


def rewrite_css(css_text, css_url, css_local_abs, enqueue):
    css_dir = os.path.dirname(css_local_abs)
    import_re = re.compile(
        r'@import\s+(?P<quote>["\'])(?P<url>[^"\']+)(?P=quote)',
        re.IGNORECASE,
    )
    url_re = re.compile(r"url\(\s*(?P<url>[^)]+?)\s*\)", re.IGNORECASE)

    def repl_import(match):
        raw = match.group("url").strip()
        abs_url = normalize_url(raw, css_url)
        if not abs_url:
            return match.group(0)
        local_abs = enqueue(abs_url)
        rel_path = os.path.relpath(local_abs, css_dir).replace(os.sep, "/")
        return match.group(0).replace(raw, rel_path)

    def repl(match):
        raw = match.group("url").strip().strip("\"'")
        if not raw or raw.startswith(("data:", "#")):
            return match.group(0)
        abs_url = normalize_url(raw, css_url)
        if not abs_url:
            return match.group(0)
        local_abs = enqueue(abs_url)
        rel_path = os.path.relpath(local_abs, css_dir).replace(os.sep, "/")
        return f"url('{rel_path}')"

    css_text = import_re.sub(repl_import, css_text)
    return url_re.sub(repl, css_text)


def clone_site(url, output_dir, progress_callback=None, log_callback=None,
               is_cancelled=None):
    """Clone one page and its assets.

    The optional callbacks are used by the desktop interface while keeping the
    original command-line API compatible. ``progress_callback`` receives
    ``(completed, total, current_url)`` and ``log_callback`` receives a message.
    """
    output_dir = os.path.abspath(output_dir)
    ensure_dir(output_dir)

    def log(message):
        if log_callback:
            log_callback(message)

    def check_cancelled():
        if is_cancelled and is_cancelled():
            raise CloneCancelled("Operação cancelada pelo usuário.")

    check_cancelled()
    log(f"Baixando página: {url}")
    html_bytes, final_url, content_type = fetch(url)
    html_text = decode_bytes(html_bytes, content_type)

    parser = AssetParser()
    parser.feed(html_text)

    base_url = final_url
    if parser.base_href:
        base_url = urljoin(base_url, parser.base_href)

    base_netloc = urlparse(base_url).netloc

    assets = {}
    download_queue = []
    url_replacements = {}

    def enqueue(abs_url):
        if abs_url in assets:
            return assets[abs_url]["local_abs"]
        local_rel = local_path_for_url(abs_url, base_netloc)
        local_abs = os.path.join(output_dir, local_rel)
        assets[abs_url] = {"local_rel": local_rel, "local_abs": local_abs}
        download_queue.append(abs_url)
        return local_abs

    def record_html_url(raw_url):
        abs_url = normalize_url(raw_url, base_url)
        if not abs_url:
            return
        local_abs = enqueue(abs_url)
        local_rel = os.path.relpath(local_abs, output_dir).replace(os.sep, "/")
        url_replacements[raw_url] = local_rel

    for raw_url in parser.asset_urls:
        record_html_url(raw_url)
    for srcset in parser.srcsets:
        for url_entry, _ in parse_srcset(srcset):
            record_html_url(url_entry)

    completed = 0
    if progress_callback:
        progress_callback(completed, len(download_queue), final_url)

    while download_queue:
        check_cancelled()
        abs_url = download_queue.pop(0)
        local_abs = assets[abs_url]["local_abs"]
        log(f"Baixando recurso: {abs_url}")
        try:
            data, final_asset_url, asset_type = fetch(abs_url)
        except Exception as exc:
            message = f"Aviso: falha ao baixar {abs_url}: {exc}"
            log(message)
            if not log_callback:
                print(f"[warn] Falha ao baixar {abs_url}: {exc}", file=sys.stderr)
            completed += 1
            if progress_callback:
                progress_callback(completed, completed + len(download_queue), abs_url)
            continue

        is_css = is_css_asset(data, asset_type, final_asset_url, local_abs)
        if is_css:
            css_text = decode_bytes(data, asset_type)
            css_text = rewrite_css(css_text, final_asset_url, local_abs, enqueue)
            write_bytes(local_abs, css_text.encode("utf-8"))
        else:
            write_bytes(local_abs, data)
        completed += 1
        if progress_callback:
            progress_callback(completed, completed + len(download_queue), abs_url)

    check_cancelled()
    updated_html = update_html(html_text, url_replacements)
    index_path = os.path.join(output_dir, "index.html")
    write_bytes(index_path, updated_html.encode("utf-8"))

    message = f"Clone concluído em: {output_dir}"
    log(message)
    if not log_callback:
        print(message)
    return {"output_dir": output_dir, "index_path": index_path,
            "downloaded_assets": completed}


def main():
    parser = argparse.ArgumentParser(description="Clona uma página e seus assets.")
    parser.add_argument("url", help="URL da página a clonar")
    parser.add_argument("output", help="Diretório de saída")
    args = parser.parse_args()

    clone_site(args.url, args.output)


if __name__ == "__main__":
    main()
