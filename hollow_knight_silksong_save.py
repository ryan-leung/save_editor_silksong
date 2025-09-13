import argparse
import base64
from typing import Tuple
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

KEY = b'UKu52ePUBwetZ9wNX88o54dnfKRu0T1l'

CSHARP_HEADER = bytes([
    0x00, 0x01, 0x00, 0x00, 0x00, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x00, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x06, 0x01, 0x00, 0x00, 0x00
])

def encode_data_length(input_bytes: bytes) -> bytes:
    length = len(input_bytes)
    raw_length_binary = bin(length)[2:][::-1]  # Convert to binary string, remove "0b" prefix, and reverse
    num_chunks = (len(raw_length_binary) + 6) // 7
    output_bytes = bytearray()

    for i in range(num_chunks):
        start = i * 7
        end = min((i + 1) * 7, len(raw_length_binary))
        chunk = raw_length_binary[start:end] + ('1' if i < num_chunks - 1 else '')
        padded_chunk = chunk.ljust(8, '0')
        byte_value = int(padded_chunk[::-1], 2)
        output_bytes.append(byte_value)

    return bytes(output_bytes)


def decode_data_length(input_bytes: bytes, offset: int) -> Tuple[int, int]:
    length = 0
    shift = 0
    i = 0
    while True:
        byte = input_bytes[offset + i]
        length |= (byte & 0x7F) << shift
        if (byte & 0x80) == 0: # Check if the most significant bit is 0
            break
        shift += 7
        i += 1
    return length, i + 1 # Return length and number of bytes read

def encrypt_file(input_path: str, output_path: str) -> None:
    with open(input_path, 'rb') as f:
        plaintext = f.read()

    cipher = AES.new(KEY, AES.MODE_ECB)
    padded_data = pad(plaintext, AES.block_size, style='pkcs7')
    ciphertext = cipher.encrypt(padded_data)

    encoded_ciphertext = base64.b64encode(ciphertext)

    # Assemble the final output bytes as per Java's saveSave method
    output_bytes = bytearray()
    output_bytes.extend(CSHARP_HEADER)
    output_bytes.extend(encode_data_length(encoded_ciphertext))
    output_bytes.extend(encoded_ciphertext)
    output_bytes.append(0x0B) # Trailing byte 11

    with open(output_path, 'wb') as f:
        f.write(output_bytes)

    print(f"File encrypted successfully to {output_path}")

def decrypt_file(input_path: str, output_path: str) -> None:
    with open(input_path, 'rb') as f:
        full_file_content = f.read()

    # Skip CSHARP_HEADER (22 bytes)
    offset = len(CSHARP_HEADER)

    # Read length of encoded_ciphertext
    encoded_ciphertext_length, bytes_read_for_length = decode_data_length(full_file_content, offset)
    offset += bytes_read_for_length

    # Extract encoded_ciphertext
    encoded_ciphertext = full_file_content[offset : offset + encoded_ciphertext_length]

    # Remove trailing byte 11 (0x0B)
    if encoded_ciphertext and encoded_ciphertext[-1] == 0x0B:
        encoded_ciphertext = encoded_ciphertext[:-1]

    # The Java code seems to have issues with newlines from the MimeEncoder,
    # and also removes a character before decoding. Python's base64 handles this more gracefully.
    # Trimming whitespace is a good equivalent to the Java logic.
    # encoded_ciphertext = encoded_ciphertext.strip() # This was commented out previously

    decoded_ciphertext = base64.b64decode(encoded_ciphertext)

    cipher = AES.new(KEY, AES.MODE_ECB)
    decrypted_data = cipher.decrypt(decoded_ciphertext)

    try:
        unpadded_data = unpad(decrypted_data, AES.block_size, style='pkcs7')
    except ValueError as e:
        print(f"Error unpadding data: {e}. The decrypted data may be corrupted or the key incorrect.")
        unpadded_data = decrypted_data # Write the raw decrypted data anyway

    with open(output_path, 'wb') as f:
        f.write(unpadded_data)

    print(f"File decrypted successfully to {output_path}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Encrypt/Decrypt Hollow Knight save files.')
    subparsers = parser.add_subparsers(dest='command', required=True)

    encrypt_parser = subparsers.add_parser('encrypt', help='Encrypt a file')
    encrypt_parser.add_argument('-i', '--input', required=True, help='Input file to encrypt')
    encrypt_parser.add_argument('-o', '--output', required=True, help='Output file to write encrypted data to')

    decrypt_parser = subparsers.add_parser('decrypt', help='Decrypt a file')
    decrypt_parser.add_argument('-i', '--input', required=True, help='Input file to decrypt')
    decrypt_parser.add_argument('-o', '--output', required=True, help='Output file to write decrypted data to')

    args = parser.parse_args()

    if args.command == 'encrypt':
        encrypt_file(args.input, args.output)
    elif args.command == 'decrypt':
        decrypt_file(args.input, args.output)
