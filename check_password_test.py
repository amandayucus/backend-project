from werkzeug.security import check_password_hash

stored = "scrypt:32768:8:1$rdbuCxDvQBOOtZQA$e4fff2740d42adc9ee702ba2faa0bf7086282b8d1928101d3c32f5781ca61a4dd2e07e27bcde5c325e42870f2fa50e8d3b1212da6c03406f1df23fe366f1709c"

print("correct:", check_password_hash(stored, "password123"))  # put the real password here
print("wrong  :", check_password_hash(stored, "not-the-right-password"))