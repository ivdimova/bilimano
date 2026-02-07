import argparse
import pathlib


def patch_html_assets(root: pathlib.Path, asset_prefix: str) -> int:
    count = 0
    for path in root.rglob("*.html"):
        data = path.read_text()
        updated = data.replace('"/assets/', f'"{asset_prefix}/assets/')
        if updated != data:
            path.write_text(updated)
            count += 1
    return count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-dir", required=True)
    parser.add_argument("--asset-prefix", required=True)
    args = parser.parse_args()

    build_dir = pathlib.Path(args.build_dir)
    patched = patch_html_assets(build_dir, args.asset_prefix.rstrip("/"))
    print(f"Patched {patched} HTML files.")


if __name__ == "__main__":
    main()
