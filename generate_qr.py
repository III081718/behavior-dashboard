# -*- coding: utf-8 -*-
"""生成仪表盘二维码：python generate_qr.py "https://你的链接.streamlit.app" """
import sys
import qrcode

url = sys.argv[1] if len(sys.argv) > 1 else "https://example.streamlit.app"
out = sys.argv[2] if len(sys.argv) > 2 else "qr.png"

qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=10, border=3)
qr.add_data(url)
qr.make(fit=True)
img = qr.make_image(fill_color="#1F4E78", back_color="white")
img.save(out)
print(f"二维码已保存：{out}")
print(f"内容：{url}")
