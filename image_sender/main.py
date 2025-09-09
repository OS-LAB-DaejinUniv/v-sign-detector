from escpos.printer import Serial
from datetime import datetime
import time
import os
from os import listdir
import json
import random
from os.path import isfile, join

p = Serial(
        devfile='/dev/ttyUSB0',
        baudrate=9600,
        bytesize=8,
        parity='N',
        stopbits=1,
        timeout=1.00,
        dsrdtr=True
)

def imgSelector():
    now = datetime.now()
    unix_time = int(time.time() * 1000)
    image_dir = "/home/ubuntu/Downloads/"
    image_files = [f for f in listdir(image_dir) if isfile(join(image_dir, f)) and f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    image_files.sort()
    if not image_files:
        print("No valid File")
        return None
    latest_image = join(image_dir, image_files[-1])
    print(f"latest image: {latest_image}")
    print(latest_image.split(image_dir)[-1])
    try:
        filename = latest_image.split(image_dir)[-1]
        timestamp_str = filename.rsplit('.', 1)[0]
        if not timestamp_str.isdigit():
            return False
        if unix_time - int(timestamp_str) < 5000:
            return latest_image
    except Exception as e:
        print(f"Error in imgSelector: {e}")
    return False

def coupon():
    import traceback
    image_dir = "/home/ubuntu/Downloads/"
    coupon_file = os.path.join(image_dir,"COUPON.txt")
    if not os.path.exists(coupon_file):
        return
    try:
        os.remove(coupon_file)

        real_coupon_dir = "/root/coupons/"
        real_coupon = [f for f in listdir(real_coupon_dir) if f.endswith('.json')]
        if not real_coupon:
            print("coupon files not found")
            p.image("/home/ubuntu/cu_exhausted.jpg", impl='bitImageColumn')
            p.cut()
            return
        real_coupon.sort()
        real_coupon_file = os.path.join(real_coupon_dir, real_coupon[0])
        with open(real_coupon_file, 'r') as f:
            coupon_data = json.load(f)
        serial = str(coupon_data.get("serial")).strip()
        expiry = str(coupon_data.get("expiry")).strip()
        value = str(coupon_data.get("value")).strip()
        print(f"QR Serial Type: {type(serial)} / Value: {serial}")

        #p.text('\n' + " " * 10 + "COUPON RECEIPT\n\n")
        p.image("/home/ubuntu/cu_title.jpg", impl='bitImageColumn') 
        p.text("-" * 32 + '\n')
        p.text("EXPIRY: " + expiry + "\n")
        p.text("BALANCE: " + value + " WON\n\n")
        p.qr(serial)
        p.cut("full")

        os.remove(real_coupon_file)
    except Exception as e:
        print(f"Error Processing Coupon: {e}")
        traceback.print_exc()

while(time.sleep(3)==None):
    if coupon():
        continue
    now = datetime.now()
    print('every 3s')
    if not imgSelector():
        continue
    p.image("/home/ubuntu/receipt_title.jpg", impl='bitImageColumn')
    p.image(imgSelector(), impl='bitImageColumn')
    p.text('\n' + " " * 10 + "WE LOVE LINUX :D\n\n")
    p.text("-" * 32 + '\n')
    p.text("PhotoTime: "+now.strftime("%Y-%m-%d %H:%M:%S")+'\n')
    p.text("-" * 32 + '\n\n')
    p.text(" " * 16 + 'Powered By OSLAB')
    p.qr("https://smartlab.os-lab.dev/recruit?from=photo_kiosk")

    p.cut("full")

