import getpass
import bcrypt

user_profiles = []

def data_importer():
    with open("user_profiles.txt" , "r") as file:
        for line in file :
            data_list = line.split("|")
            user_data = {
                username : data_list[0].strip(),
                email : data_list[1].strip(),
                password_encrypted : data_list[2].strip()
            }
            user_profiles.append(user_data)
                

def check_username(username : str) :
    for i in username:
        if not(i == '@' or i == '_'):
            if i.isalnum() == False:
                return [False,'special chracter']
    for data_ in user_profiles:
        if data_["username"] == username:
            return [False, 'not_unique']
    return [True , "valid"]

def password_check(password : str) :
    pass_has_lower = False
    pass_has_upper = False
    pass_has_specail = False
    pass_length = False
    for i in password:
        if i.isalnum() == False :
            pass_has_specail = True
        if not(i.upper == i) :
            pass_has_lower = True
        if not(i.lower == i) :
            pass_has_upper = True
    if len(password) >= 8 and len(password) <= 16:
        pass_length = True
    return (pass_has_upper and pass_has_lower and pass_has_specail and pass_length)

def login_validator(username , password):
    for data_ in user_profiles:
        if username == data_["ussername"]:

            return [False , ""]
        

print("""                       WELCOME TO THE LAST WITNESS
Built by : Syed Meesum Abbas
           Meesum Riasat
           Rida Sarfraz
           Farzeen Irfan
           
Summary : The player first registers or logs in. After login, the player opens the detective dashboard and
        chooses a case and difficulty. During the investigation, the player can visit locations, inspect 
        evidence, question suspects, connect clues, verify evidence, read the case journal, and request hints.
        The player then makes a final accusation and receives an ending, score, rank, and achievements. 
        
        Please Login or Register.
        Press 1 for Login 
        Press 2 for Register
        Press 0 for Exit""")
type_login = int(input(""))

logged_in = False
# data_importer()

while(not(logged_in)):
    if(type_login == 1):
        username_ = input("Enter your Username :")
        password = getpass.getpass("Enter your password (it won't show on screen) :")
        print(password)


    if(type_login == 2):
        username_valid = False
        while(not(username_valid)):
            print("""
Rules for Usernames :
    1. A username must be unique and will be rejected if it is already taken
    2. No specail characters or space is allowed excpet of '@' and '_'
""")
            username_ = input("Enter your Username :")
            username_result = check_username(username_)
            if(username_result[0]):
                username_valid = True
                password = getpass.getpass("Enter your password (it won't show on screen) :")
                password_valid = password_check(password)
                while(password_valid)
                salt = bcrypt.gensalt()
                password_bytes = password.encode("utf-8")
                password_hashed_bytes = bcrypt.hashpw(password_bytes, salt)
                password_hashed = password_hashed_bytes.decode('utf-8')
                print(password_hashed)
            else:
                print(f" Sorry! Your Username is not acceptable because it is {username_result[1]}")

