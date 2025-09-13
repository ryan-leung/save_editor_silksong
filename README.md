# Hollow Knight Save File Encryption/Decryption Tool

This Python script provides functionality to encrypt and decrypt Hollow Knight save files. It uses AES encryption with a specific key and follows a particular format to ensure compatibility with the game's save file structure.

## Requirements

- Python 3.x
- PyCryptodome library (`pip install pycryptodome`)

## Usage

The script can be used to either encrypt or decrypt files. It accepts command-line arguments to specify the input and output files.

### Encrypt a file

```bash
python hollow_knight_save.py encrypt -i <input_file> -o <output_file>
```

### Decrypt a file

```bash
python hollow_knight_save.py decrypt -i <input_file> -o <output_file>
```
