import qrcode

def create_qr(address_name):
    # yaha direct address name store kar re
    data = address_name   # example: "A12"

    qr_img = qrcode.make(data)
    file_name = f"{address_name}.png"
    qr_img.save(file_name)
    print(f"QR saved as {file_name}")

# call
create_qr("A25")
