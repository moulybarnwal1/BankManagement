from pathlib import Path
import json
import random 
import string 
class Bank:
    database = 'database.json'
    data = []

    try:
        if Path(database).exists():
            with open(database) as fs:
                data = json.loads(fs.read())
        else:
            print("sorry we are facing some issues")
    
    except Exception as err:
        print(f"An error occured as {err} ")
    
    @classmethod
    def __update(cls):
        with open(cls.database, 'w') as fs:
            fs.write(json.dumps(cls.data))
    
    @staticmethod
    def __accountno():
        alpha = random.choices(string.ascii_letters,k = 5)
        digits = random.choices(string.digits,k= 4)
        id = alpha + digits 
        random.shuffle(id)
        return "".join(id)


    def createaccount(self):
        d = {
            "name":input("please tell your name: "),
            "email": input("please tell your mail : "),
            "phone No.":int(input("Tell your phone Number")),
            "pin":int(input("please tell your pin (4 digit)")),
            "Account No.":Bank.__accountno(),
            'balance':0           
            }
        print(f"please note down your account number :{d['Account No.']}")
        if len(str(d['pin'])) != 4:
            print("please review your pin ")
        
        elif len(str(d["phone No."])) != 10:
            print("please review your phone number")
        else:
            Bank.data.append(d)
            Bank.__update()
    
    def deposite_money(self):
        accNo = input("Enter your account no.")
        pin = int(input("Enter your pin: "))
        user_data = [i for i in Bank.data if i['Account No.']==accNo and i["pin"]==pin]
        print(user)    
        if not user_data:
            print("user not found")
        else:
            amount = int(input("Enter amount to be deposited: "))
            if amount <= 0:
                print("Invalid amount")
            elif amount > 10000:
                print("Greater than 10000")
            else:
                user_data[0]['balance'] += amount
                Bank.__update()
                print("Amount credited")

    def withdraw_money(self):
        accNo = input("Enter your account no.")
        pin = int(input("Enter your pin: "))
        user_data = [i for i in Bank.data if i['Account No.']==accNo and i["pin"]==pin]  
        if not user_data:
            print("user not found")
        else:
            amount = int(input("Enter amount to be withdraw: "))
            if amount <= 0:
                print("Invalid amount")
            elif amount > 10000:
                print("Greater than 10000")
            else:
                if user_data[0]['balance'] < amount:
                    print("Insufficent Balance")
                else:
                    user_data[0]['balance'] -=amount
                    Bank.__update()
                    print("Amount Debited")
        
    def details(self):
        accNo = input("Enter your account no.")
        pin = int(input("Enter your pin: "))
        user_data = [i for i in Bank.data if i['Account No.']==accNo and i["pin"]==pin]  
        if not user_data:
            print("user not found")
        else:
            for i in user_data[0]:
                print(i,user_data[0][i])

    def update_details(self):
        accNo = input("Enter your account no.")
        pin = int(input("Enter your pin: "))
        user_data = [i for i in Bank.data if i['Account No.']==accNo and i["pin"]==pin]  
        if not user_data:
            print("User not found")
        else:
            print("You cannot change Account Number")
            print("Now update your details and skip it if you don't want to update")        
            #name,email,phone,pin
            new_data = {
                'name': input("Enter your new name: "),
                'email': input("Enter your new email: "),
                'phone No.': int(input("Enter you new phone no.: ")),
                'pin':int(input('Enter new pin: '))
            }
            # Handel the skipped values
            for i in new_data:
                if new_data[i] == "":
                    new_data[i] = user_data[0][i]
            print(new_data)

            #we have to update new data to database
            for i in user_data[0]:
                if user_data[0][1] == new_data[i]:
                    continue
                else:
                    if new_data[i].isnumeric():
                        user_data[0][i] = int(new_data[i])
                    else:
                        user_data[0][i] = new_data[i]
            print(user_data)


user = Bank()
print("press 1 for creating an account ")
print("press 2 to deposit money")
print("press 3 to withdraw money")
print("press 4 for details ")
print("press 5 for updating the details ")
print("press 6 for deleting the account")

check = int(input("tell your choice : - "))

if check == 1:
    user.createaccount()

if check == 2:
    user.deposite_money()

if check == 3:
    user.withdraw_money()


if check == 4:
    user.details()

if check == 5:
    user.update_details()











# d = [{'a':1,'b':2,'c':3}]
# d1 = [{'d':4,'e':5}]
# d[0]['c'] = d1[0]['d']
# print(d)



# user_data = [{"name": "Aarav Sharma", "email": "aarav@gmail.com", "phone No.": 9876543210, "pin": 1234, "Account No.": "6AN2wgI52", "balance": 1000}]

# new_data = {'name':'','email':'tanishq@gmail.com','phone No.':1234567890,'pin':6666}
# for i in new_data:
#     data[0][i] = new_data[i]

# print(data)

# if new_data['name'] == "":
#     new_data['name'] = data[0]['name']
# print(new_data)



