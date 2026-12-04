import asyncio, pathlib, sys
from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARDS = ["dmd", "ccsd", "workforce", "safety", "pdp", "neural", "moneyball", "llm", "vinrecordhub", "xg"]

async def main(site_index: str, chrome: str | None):
    url = pathlib.Path(site_index).resolve().as_uri() + "?capture"
    (ROOT / "assets/cards").mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        kw = {"executable_path": chrome} if chrome else {}
        browser = await p.chromium.launch(args=["--no-sandbox"], **kw)
        page = await browser.new_page(viewport={"width": 1280, "height": 1000}, device_scale_factor=2)
        await page.goto(url)
        await page.evaluate("document.fonts.ready")
        await page.wait_for_timeout(500)
        await page.locator(".hero").screenshot(path=ROOT / "assets/banner.png", omit_background=True)
        await page.locator(".toolbox").screenshot(path=ROOT / "assets/skills.png", omit_background=True)
        await page.locator(".quotes").screenshot(path=ROOT / "assets/recommendations.png", omit_background=True)
        await page.locator(".certs").screenshot(path=ROOT / "assets/certifications.png", omit_background=True)
        for cid in CARDS:
            await page.locator(f"#{cid}").screenshot(path=ROOT / f"assets/cards/{cid}.png", omit_background=True)
        await browser.close()
    shrink(ROOT / "assets")

def shrink(folder: pathlib.Path):
    try:
        import io, imagequant
        from PIL import Image
    except ImportError:
        return
    for p in folder.rglob("*.png"):
        q = imagequant.quantize_pil_image(Image.open(p).convert("RGBA"), dithering_level=1.0, max_colors=256)
        buf = io.BytesIO(); q.save(buf, "PNG", optimize=True); p.write_bytes(buf.getvalue())

if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
