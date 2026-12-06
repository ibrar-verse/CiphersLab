def letter_to_num(ch):
    letter = ch.upper()
    return ord(letter) - ord("A")
def num_to_letter(num):
    letter=chr(num%26+ord("A"))
    return letter

def char_to_bits(ch):
    return f"{ord(ch):08b}"
def bits_to_char(bits):
    return chr(int(bits, 2))
