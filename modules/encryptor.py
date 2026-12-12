"""Encryptor module - AES encryption with RSA key exchange."""


def get_info():
    return {
        "name": "Encryptor",
        "description": "AES 128 encryption with RSA key exchange",
        "category": "encryptor",
    }


def run():
    import sys
    import os
    import re
    from time import sleep

    try:
        from progress.bar import Bar
    except ImportError:
        Bar = None

    from Crypto.PublicKey import RSA
    from Crypto.Random import get_random_bytes
    from Crypto.Cipher import AES, PKCS1_OAEP

    class Encrypto:
        version = "1.01"
        username = ""
        password = ""
        fileName = "PASS.txt"
        Key = ""

        def __init__(self):
            print(
                "################################### WELCOME TO THE ENCRYPTOR BY AINC########################################\n\n\t\t\t\t\tThis is your own mobile vault"
            )

            self.username = input(
                "\nPlease enter the username you wish to add for encryption: \n"
            )
            self.password = input(
                "\nPlease enter the password to evaluate: \n"
            )
            print("We shall now be storing your password securely in a file...initialising setup please wait..")

            with open(self.fileName, "w+") as f:
                f.write("############################################### Welcome to The VAULT ##########################################")
                f.write("\n\n##########UserName##########\n" + self.username)
                f.write("\n\n##########Password##########\n" + self.password)

            if Bar:
                bar = Bar('Adding to file', max=3)
                for i in range(3):
                    sleep(1)
                    bar.next()
                bar.finish()

        # Generate RSA KEY to allow encryption
        def RSA_gen(self):
            print(
                "\n\n**************************************Initialising Encryption*****************************************************\nBefore beginning you might want to check out the following points\n1) Encryption is a highly detailed and memory intensive process , be sure to have minimum hardware requirements before running the Encryptor.\n2) We at AINC are not responsible for any loss of data in case of loss of The Key of your encypted file.\n3) Make sure to never send The Key over internet or any media.\n"
            )
            choice = input("Do you want to continue? (y/n):\n")

            if choice in ("y", "Y", "Yes", "yes", "YES"):
                if Bar:
                    bar = Bar('Generating Secure Key', max=2)
                    for i in range(2):
                        sleep(1)
                        bar.next()
                    bar.finish()

                Key = "".join(
                    random.choice(
                        "__import__('string').ascii_uppercase + __import__('string').digits"
                    )
                    for _ in range(6)
                )
                self.Key = Key

                print(
                    "\n\nThis shall be your key that you may use for decrypting your file, keep it safe and NEVER share it with any unauthorized person/software. \n" + Key
                )

                R_enc_key = RSA.generate(2048)
                encrypted_key = R_enc_key.exportKey(
                    passphrase=self.Key, pkcs=8, protection="scryptAndAES128-CBC"
                )
                with open("my_private_rsa_key.bin", "wb") as f:
                    f.write(encrypted_key)
                with open("my_rsa_public_key.pem", "wb") as f:
                    f.write(R_enc_key.publickey().exportKey())
            else:
                print("\nNo Problem! Let's do this again someday!")

        # Basic password evaluator
        def Evaluator(self):
            passw = self.password

            if len(passw) <= 6:
                print("The password must be between 6 and 12 characters.\n")
                return 1
            else:
                password_scores = {0: "Horrible", 1: "Weak", 2: "Medium", 3: "Strong"}
                password_strength = dict.fromkeys(["has_upper", "has_lower", "has_num"], False)
                if re.search(r"[A-Z]", passw):
                    password_strength["has_upper"] = True
                if re.search(r"[a-z]", passw):
                    password_strength["has_lower"] = True
                if re.search(r"[0-9]", passw):
                    password_strength["has_num"] = True

                score = len([b for b in password_strength.values() if b])

                if password_scores[score] == "Weak":
                    print(
                        "\nYour password score is: Weak!\nHere's what you should try-\n1) Ensure that your password contains atleast one capital letter.\n2) Use numbers 0-9 in your password to make it stronger! \n3) Use symbols where possible to make it even more credible\n"
                    )
                elif password_scores[score] == "Medium":
                    print(
                        "\nYour password score is: Good Enough!\nYou already have a decent password score, try the following to get even better rating!-\n1) Ensure that your password contains atleast one capital letter.\n2) Use numbers 0-9 in your password to make it stronger! \n3) Use symbols where possible to make it even more credible\n"
                    )
                else:
                    print(
                        "\nYour password score is: Awesome!\nThis password activates god mode! Congrats you are protected!\nDon't forget to change your password regularly to prevent any hacks!\n"
                    )

        # Encryption using AES OAEP
        def encrypt(self):
            chunksize = 64 * 1024
            pub_key = input("Enter the path to your public key:(e.g /home/pub_key.pem)\n")
            with open("PASS.txt", "rb") as infile:
                with open("AINC_encrypted_File.bin", "wb") as outfile:
                    from Crypto.PublicKey import RSA as RSA_import
                    recipient_key = RSA_import.import_key(
                        open(pub_key).read()
                    )
                    session_key = get_random_bytes(16)
                    cipher_rsa = PKCS1_OAEP.new(recipient_key)
                    outfile.write(cipher_rsa.encrypt(session_key))

                    cipher_aes = AES.new(session_key, AES.MODE_EAX)

                    while True:
                        chunk = infile.read(chunksize)
                        if len(chunk) == 0:
                            break
                        elif len(chunk) % 16 != 0:
                            chunk += b" " * (16 - len(chunk) % 16)

                        ciphertext, tag = cipher_aes.encrypt_and_digest(chunk)

                        outfile.write(cipher_aes.nonce)
                        outfile.write(tag)
                        outfile.write(ciphertext)

                        os.remove("PASS.txt")
                        if Bar:
                            bar = Bar('Encrypting File', max=2)
                            for i in range(2):
                                sleep(1)
                                bar.next()
                            bar.finish()
                        print("Successfully completed encrypting the file!")

        # Decrypting the data
        def decrypt(self):
            Key = input("Enter your secret Key:\n")
            with open("AINC_encrypted_File.bin", "rb") as fobj:
                with open("decrypted.txt", "wb") as outfile:
                    private_key = RSA.import_key(
                        open("my_private_rsa_key.bin").read(), passphrase=Key
                    )
                    enc_session_key, nonce, tag, ciphertext = [
                        fobj.read(x)
                        for x in (
                            private_key.size_in_bytes(),
                            16,
                            16,
                            -1,
                        )
                    ]

                    cipher_rsa = PKCS1_OAEP.new(private_key)
                    session_key = cipher_rsa.decrypt(enc_session_key)
                    cipher_aes = AES.new(
                        session_key, AES.MODE_EAX, nonce
                    )
                    data = cipher_aes.decrypt_and_verify(ciphertext, tag)
                    outfile.write(data)

                    if Bar:
                        bar = Bar('Decrypting File', max=2)
                        for i in range(2):
                            sleep(1)
                            bar.next()
                        bar.finish()
                        print("Successfully completed Decrypting the file!")

    e = Encrypto()
    print("\nGreat Job! Now that we have our setup successfully initialised, what would you like to do?")
    while True:
        choice = input(
            "\n1) Get the current password appraised.\n2) Encrypt your current Username and Password File.\n3) Decrypt an existing file (Secret key needed)\n4) Generate a new RSA key pair. \n5) Quit for now.\n(Enter your choices as 1-5)\n"
        )

        if choice == "1":
            e.Evaluator()
        elif choice == "2":
            e.encrypt()
        elif choice == "3":
            e.decrypt()
        elif choice == "4":
            e.RSA_gen()
        elif choice == "5":
            print("\nThank you for using the Encryptor by AINC! Hope to see you soon!")
            break
        else:
            print("Wrong input, please enter again!")