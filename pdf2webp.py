import argparse
import io
import os
import fitz  # PyMuPDF
from PIL import Image

WEBP_MAX_DIM = 16383


def pdf_to_lossless_webp(pdf_path: str, output_dir: str, dpi: int = 300):
    os.makedirs(output_dir, exist_ok=True)
    doc = fitz.open(pdf_path)

    print(f"開始無損轉換：{pdf_path}（共 {len(doc)} 頁, 目標 DPI={dpi}）")

    for page_index in range(len(doc)):
        page = doc[page_index]
        # 取得頁面原始尺寸（單位為 point，1 inch = 72 points）
        rect = page.rect
        max_pts = max(rect.width, rect.height)

        # 計算在目標 DPI 下的像素長度，若超過 16383 則自動降到安全上限
        estimated_px = (max_pts / 72.0) * dpi
        if estimated_px > WEBP_MAX_DIM:
            safe_dpi = int((WEBP_MAX_DIM / max_pts) * 72)
            print(f"  [注意] 第 {page_index + 1} 頁尺寸過大，DPI 自動由 {dpi} 調整為 {safe_dpi} 以符合 WebP 上限")
            actual_dpi = safe_dpi
        else:
            actual_dpi = dpi

        pix = page.get_pixmap(dpi=actual_dpi, alpha=False)
        img = Image.open(io.BytesIO(pix.tobytes("png")))

        filename = f"page_{page_index + 1:03d}.webp"
        output_path = os.path.join(output_dir, filename)
        img.save(output_path, format="WEBP", lossless=True, method=6)
        print(f"  [完成] {filename} ({img.width}x{img.height} px)")

    doc.close()
    print(f"\n轉換完成！圖片已存至資料夾：{output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="將 PDF 無損轉為 WebP 圖片（自動防呆 16383px 上限）")
    parser.add_argument("pdf", help="輸入的 PDF 檔案路徑")
    parser.add_argument("-o", "--out", default="webp_output", help="輸出資料夾名稱 (預設: webp_output)")
    parser.add_argument("--dpi", type=int, default=300, help="目標解析度 DPI (預設: 300)")

    args = parser.parse_args()
    pdf_to_lossless_webp(args.pdf, args.out, args.dpi)
