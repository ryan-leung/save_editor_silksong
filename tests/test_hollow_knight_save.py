
import unittest
import os
import sys

# Add the parent directory to the sys.path to allow imports from the main script
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from hollow_knight_silksong_save import encode_data_length, decode_data_length, encrypt_file, decrypt_file

class TestSaveLoad(unittest.TestCase):

    def test_encode_decode_length(self):
        test_cases = [
            (b'\x01\x02\x03', b'\x03'),
            (b'\x00' * 127, b'\x7f'),
            (b'\x00' * 128, b'\x80\x01'),
            (b'\x00' * 16383, b'\xff\x7f'),
            (b'\x00' * 16384, b'\x80\x80\x01'),
        ]

        for data, expected_encoded in test_cases:
            with self.subTest(data=data):
                encoded = encode_data_length(data)
                self.assertEqual(encoded, expected_encoded)
                
                decoded, bytes_read = decode_data_length(expected_encoded, 0)
                self.assertEqual(decoded, len(data))
                self.assertEqual(bytes_read, len(expected_encoded))

    def test_encrypt_decrypt_file(self):
        input_dir = "test_data"
        output_dir = "test_output"
        os.makedirs(input_dir, exist_ok=True)
        os.makedirs(output_dir, exist_ok=True)

        # Create a dummy file to encrypt
        input_filepath = os.path.join(input_dir, "test_input.txt")
        with open(input_filepath, "w") as f:
            f.write("This is a test file for encryption and decryption.")

        # Encrypt the file
        encrypted_filepath = os.path.join(output_dir, "test_encrypted.dat")
        encrypt_file(input_filepath, encrypted_filepath)
        self.assertTrue(os.path.exists(encrypted_filepath))

        # Decrypt the file
        decrypted_filepath = os.path.join(output_dir, "test_decrypted.txt")
        decrypt_file(encrypted_filepath, decrypted_filepath)
        self.assertTrue(os.path.exists(decrypted_filepath))

        # Compare the original and decrypted file content
        with open(input_filepath, "r") as f_in, open(decrypted_filepath, "r") as f_out:
            self.assertEqual(f_in.read(), f_out.read())

        # Clean up the created files and directories
        os.remove(input_filepath)
        os.remove(encrypted_filepath)
        os.remove(decrypted_filepath)
        os.rmdir(input_dir)
        os.rmdir(output_dir)

if __name__ == '__main__':
    unittest.main()
