import re
import os
import json as js
import tkinter as tk

from tkinter import messagebox, Toplevel
from datetime import datetime

###########################
#         CLASSES         #
###########################

class InsufficientStockError(Exception):
    """Exception for handling errors related to out-of-stock stuff"""
    pass

class Window(Toplevel):
    """substitute TopLevel class"""
    def __init__(self, title, geometry, resizable):
        super().__init__() # No root needed for this class

        self.title(title)
        self.geometry(geometry)
        self.resizable(resizable[0], resizable[1])

class Product:
    """A class for handling data for ordinary products"""
    def __init__(self, code, name, category, price, stock, min_stock):
        self.code      = code
        self.name      = name
        self.category  = category
        self.price     = price
        self.stock     = stock
        self.min_stock = min_stock

    # Needed for using obj_name['property']
    def __getitem__(self, name):
        return getattr(self, name)

    def is_stock_low(self):
        """Are we low on stock?"""
        if self.stock < self.min_stock:
            return True
        else:
            return False

    def sell(self, amount):
        """sells the desired product"""
        global mycredits

        if amount < 0:
            raise ValueError("Cannot purchase in negative numbers!")
        elif amount > self.stock:
            raise InsufficientStockError("Cannot purchase more than what is available!")
        elif mycredits < self.price*amount:
            messagebox.showerror("پیغام", "موجودی شما از قیمت تمام شده کمتر است")
            return False
        else:
            mycredits  -= self.price*amount
            self.stock -= amount
            messagebox.showinfo("پیغام", "خزید شما با موفقیت انجام شد")
            return True

    def getdict(self):
        """return product data in the form of a dictionary"""
        return {"name": self.name, "category": self.category, "price": self.price,
                "stock": self.stock, "min_stock": self.min_stock, "perishable": False}

class PerishableProduct(Product):
    """A class for handling the data of limited-time products"""
    def __init__(self, code, name, category, price, stock, min_stock, exp_date):
        super().__init__(code, name, category, price, stock, min_stock)
        self.exp_date = exp_date

    def is_expired(self):
        """Has the product expired yet?"""

        # year/month/day
        if self.exp_date[0] > datetime.year:
            return True
        elif self.exp_date[1] > datetime.month:
            return True
        elif self.exp_date[2] > datetime.day:
            return True
        else:
            return False

    def sell(self, amount):
        """sells the desired product"""
        global mycredits

        if amount < 0:
            raise ValueError("Cannot purchase in negative numbers!")
        elif amount > self.stock:
            raise InsufficientStockError("Cannot purchase more than what is available!")
        elif mycredits < self.price*amount:
            messagebox.showerror("پیغام", "موجودی شما از قیمت تمام شده کمتر است")
            return False
        elif self.is_expired():
            messagebox.showerror("پیغام", "این کالا منقضی شده است")
        else:
            mycredits  -= self.price*amount
            self.stock -= amount
            messagebox.showinfo("پیغام", "خزید شما با موفقیت انجام شد")
            return True

    def getdict(self):
        """return product data in the form of a dictionary"""
        return {"name": self.name, "category": self.category, "price": self.price,
                "stock": self.stock, "min_stock": self.min_stock, "exp_date": self.exp_date,
                "perishable": False}

###########################
#        CONSTANTS        #
###########################

OPTIONS         = ['code', 'name', 'category', 'price', 'stock', 'minimum stock']
DEFAULT_PRODUCT = Product("", "", "", 0, 0, 0)

###########################
#        VARIABLES        #
###########################

mycredits = 0
products  = [DEFAULT_PRODUCT]

###########################
#        FUNCTIONS        #
###########################

def evaluate_code(code):
    """evaluates the product's code"""
    codeval = code.upper()

    if len(codeval) != 8: # ABC12345
        return 0 # Bad length
    elif len(re.findall("[A-Z]", codeval[:3])) != 3:
        return 1 # Bad first code
    elif len(re.findall("[0-9]", codeval[3:])) != 5:
        return 2 # Bad last code
    else:
        return 3 # Good code

def evaluate_num(numbers):
    """evaluates the number-based entries"""
    for i in numbers:
        if i < 0:
            return False
    return True

def find_correct_code(string):
    """unused function for detecting code in bits of a string (ABC12345)"""
    strinput = str(string).upper()

    print(strinput)
    print("Strings with ABC12345 formatting:", re.findall("[A-Z]{3}[0-9]{5}", strinput))

def add_product():
    """adds a product to the list"""
    def add():
        code = entries[0].get().strip()

        for j in entries: # catch empty entries
            if j.get() == '':
                messagebox.showerror('خطا', 'یکی از ورودی ها خالی است')
                return
        for i in products:
            if code == i.code: # check code availability
                messagebox.showerror('خطا', 'کد تکراری است')
                return

        match evaluate_code(code):
            case 0: messagebox.showerror('خطا', 'کد دارای طول نادرست است')
            case 1: messagebox.showerror('خطا', 'بخش اول کد نادرست است')
            case 2: messagebox.showerror('خطا', 'بخش دوم کد نادرست است')
            case 3:
                try: 
                    if evaluate_num([int(entries[3].get()), int(entries[4].get()), int(entries[5].get())]):
                        products.append(Product(code, entries[1].get(), entries[2].get(),
                                                int(entries[3].get()), int(entries[4].get()), int(entries[5].get())))
                    else:
                        messagebox.showerror('خطا', 'یکی از ورودی های عددی، کمتر از صفر است')
                        return
                except ValueError:
                    messagebox.showerror('خطا', 'یکی از ورودی های عددی، غیر قابل پردازش است')
                    return
                else:
                    root.destroy()

    values  = [tk.StringVar]*6
    entries = []
    root    = Window('افزودن کالا', "230x270+450+200", (False, False))
    num     = 0

    for i in OPTIONS:
        tk.Label(root, text='Product '+i+':').pack(side='top')
        entries.append(tk.Entry(root, width=25, textvariable=values[num]))

        entries[num].pack(side='top')
        num += 1

    tk.Button(root, text='OK', width=10, command=add).pack(side='bottom')

def show_products():
    """displays products"""
    root      = Window('نمایش کالا ها', "250x170", (False, False))
    listframe = tk.Frame(root)
    listbox   = tk.Listbox(listframe, width=40, height=8)
    scrollbar = tk.Scrollbar(listframe, orient="vertical", command=listbox.yview)

    scrollbar.pack(side='right', fill="y")
    listframe.pack(side='top')
    listbox.pack(side='left', pady=3)

    listbox.config(yscrollcommand=scrollbar.set)

    for i in products:
        if i != DEFAULT_PRODUCT:
            if type(i) == Product:
                string = f"{i.code} | {i.name} | {str(i.price)} | {i.category} | {str(i.stock)} | {str(i.min_stock)}"
            elif type(i) == PerishableProduct:
                string = f"{i.code} | {i.name} | {str(i.price)} | {i.category} | {str(i.stock)} | {str(i.min_stock)} | {i.exp_date}"
            listbox.insert(tk.END, string)

    tk.Button(root, text='OK', width=10, command=root.destroy).pack(side='top')

def search_product():
    """ordinary search function"""
    DEFAULT_TEXT = "مبنای جست و جو را انتخاب کنید"

    def menu_search_type(window):
        if window != None:
            window.destroy()

        root   = Window('جست و جوی کالا', "250x120", (False, False))
        optvar = tk.StringVar(value=DEFAULT_TEXT)

        tk.OptionMenu(root, optvar, *OPTIONS).pack(side='top', pady=5)

        tk.Button(root, text='بعدی', width=10, command=lambda:menu_search(root, optvar.get())).pack(side='top', pady=3)
        tk.Button(root, text='لغو', width=10, command=root.destroy).pack(side='top', pady=3)

    def menu_search(window, value):
        def locate_item(item):
            listbox.delete(0, tk.END)

            if value in OPTIONS[3:5]:
                try:
                    if not evaluate_num([int(item)]):
                        messagebox.showerror('خطا', 'ورودی منفی است')
                        return
                except ValueError:
                    messagebox.showerror('خطا', 'عدم توانایی در پردازش عدد')
                    return
            elif value == OPTIONS[0]:
                item = item.strip()
                match evaluate_code(item):
                    case 0: messagebox.showerror('خطا', 'کد دارای طول نادرست است'); return
                    case 1: messagebox.showerror('خطا', 'بخش اول کد نادرست است');   return
                    case 2: messagebox.showerror('خطا', 'بخش دوم کد نادرست است');   return

            if value == OPTIONS[5]:
                CHECKVAL = 'min_stock'
            else:
                CHECKVAL = value

            productlist = []

            for i in products:
                if item == str(i[CHECKVAL]):
                    if type(i) == Product():
                        productlist.append(f"{i.code} | {i.name} | {str(i.price)} | {i.category} | {str(i.stock)} | {str(i.min_stock)}")
                    elif type(i) == PerishableProduct():
                        productlist.append(f"{i.code} | {i.name} | {str(i.price)} | {i.category} | {str(i.stock)} | {str(i.min_stock)} | {i.exp_date}")

            if productlist == []:
                messagebox.showwarning('خطا', 'کالایی یافت نشد')
                return

            for i in productlist:
                listbox.insert(tk.END, i)
                    
        if value != DEFAULT_TEXT:
            window.destroy()

            root    = Window('جست و جوی کالا', "310x240", (False, False))
            lbltext = f"Enter the {value} in the field below:"
            entvar  = tk.StringVar(root)

            tk.Label(root, text=lbltext).pack(side='top')
            tk.Entry(root, width=20, textvariable=entvar).pack(side='top')

            listframe = tk.Frame(root)
            listbox   = tk.Listbox(listframe, width=40, height=8)
            scrollbar = tk.Scrollbar(listframe, orient="vertical", command=listbox.yview)

            scrollbar.pack(side='right', fill="y")
            listframe.pack(side='top')
            listbox.pack(side='left', pady=3)
        
            listbox.config(yscrollcommand=scrollbar.set)

            tk.Button(root, text='جست و جو', width=10, command=lambda:locate_item(entvar.get())).pack(side='top', pady=3)
            tk.Button(root, text='قبلی', width=10, command=lambda:menu_search_type(root)).pack(side='top', pady=3)

    menu_search_type(None)

def update_product():
    """updates a product"""
    def update():
        code = entries[0].get().strip()

        for j in entries: # catch empty entries
            if j.get() == '':
                messagebox.showerror('خطا', 'یکی از ورودی ها خالی است')
                return

        for i in products:
            if code == i.code: # check code availability
                match evaluate_code(code):
                    case 0: messagebox.showerror('خطا', 'کد دارای طول نادرست است')
                    case 1: messagebox.showerror('خطا', 'بخش اول کد نادرست است')
                    case 2: messagebox.showerror('خطا', 'بخش دوم کد نادرست است')
                    case 3:
                        try:
                            if evaluate_num([int(entries[3].get()), int(entries[4].get()), int(entries[5].get())]):
                                i = Product(code, entries[1].get(), entries[2].get(),
                                            int(entries[3].get()), int(entries[4].get()), int(entries[5].get()))
                            else:
                                messagebox.showerror('خطا', 'یکی از ورودی های عددی، کمتر از صفر است')
                                return
                        except ValueError:
                            messagebox.showerror('خطا', 'یکی از ورودی های عددی، غیر قابل پردازش است')
                            return
                        else:
                            root.destroy()
                            return
        messagebox.showwarning('خطا', 'کالایی یافت نشد')
    
    values  = [tk.StringVar]*6
    entries = []
    root    = Window('ویرایش کالا', "230x270+450+200", (False, False))
    num     = 0

    for i in OPTIONS:
        tk.Label(root, text='Product '+i+':').pack(side='top')
        entries.append(tk.Entry(root, width=25, textvariable=values[num]))

        entries[num].pack(side='top')
        num += 1

    tk.Button(root, text='OK', width=10, command=update).pack(side='bottom')

def delete_product():
    """deletes a product"""
    def delete():
        code = entvar.get().strip()

        if code == '':
            messagebox.showerror('خطا', 'کد خالی است')
            return
        else:
            match evaluate_code(code):
                case 0: messagebox.showerror('خطا', 'کد دارای طول نادرست است'); return
                case 1: messagebox.showerror('خطا', 'بخش اول کد نادرست است');   return
                case 2: messagebox.showerror('خطا', 'بخش دوم کد نادرست است');   return

        for i in products:
            if code == i.code:
                products.remove(i)
                messagebox.showinfo('پیغام', 'کالا با موفقیت حذف شد')
                return

    root   = Window('حذف کالا', "230x80", (False, False))
    entvar = tk.StringVar()

    tk.Label(root, text='کد کالای مورد نظر را وارد کنید').pack(side='top')
    tk.Entry(root, width=25, textvariable=entvar).pack(side='top', pady=3)
    tk.Button(root, text='OK', width=10, command=delete).pack(side='top', pady=3)

def sell_product():
    """sells a desired product"""
    def sell():
        code = entries[0].get().strip()

        for i in products:
            if code == i.code:
                try:
                    if i.sell(int(entries[1].get())):
                        with open("sells.txt", "+a", encoding="utf-8") as file:
                            result = (f"User bought {entries[1].get()} sample(s) of product with name {i.name} and code {i.code}. {int(entries[1].get())*i.price} "
                                      f"Rials removed from bank account, {mycredits} remain. Date of purchase: {datetime.today()}\n")

                            label.configure(text=f"Credits: {mycredits} Rials") # update label
                            file.write(result)
                except ValueError:
                    messagebox.showerror('خطا', 'تعداد غیر قابل پرداشز است')
                return

    LABELS  = ['code', 'amount']
    values  = [tk.StringVar]*2
    entries = []
    root    = Window('خرید کالا', "230x170", (False, False))
    label   = tk.Label(root, text=f"Credits: {mycredits} Rials")
    num     = 0

    for i in LABELS:
        tk.Label(root, text='Product '+i+':').pack(side='top', pady=3)
        entries.append(tk.Entry(root, width=25, textvariable=values[num]))

        entries[num].pack(side='top', pady=3)
        num += 1

    label.pack(side='top', pady=3)
    tk.Button(root, text='OK', width=10, command=sell).pack(side='top', pady=3)

def low_stock_report():
    """reports products with stock lower than the minimum"""
    num = 0

    for i in products:
        if i.is_stock_low() and i != DEFAULT_PRODUCT:
            num += 1

    report_text = str(num)+"کالا در انبار در حال اتمام موجودی هستند "
    messagebox.showinfo("پیام", report_text)

def inventory_value_report():
    """returns the overall value of the inventory"""
    sum = 0

    for i in products:
        sum += i.price*i.stock

    report_text = f"{sum} ارزش تمام کالا های موجود به ریال برابر است با"
    messagebox.showinfo("پیام", report_text)

def advanced_search():
    """'advanced' search function"""
    DEFAULT_TEXT = "مبنای جست و جو را انتخاب کنید"

    def menu_search_type(window):
        if window != None:
            window.destroy()

        root   = Window('جست و جوی پیشرفته کالا', "250x120", (False, False))
        optvar = tk.StringVar(value=DEFAULT_TEXT)

        tk.OptionMenu(root, optvar, *OPTIONS).pack(side='top', pady=5)

        tk.Button(root, text='بعدی', width=10, command=lambda:menu_search(root, optvar.get())).pack(side='top', pady=3)
        tk.Button(root, text='لغو', width=10, command=root.destroy).pack(side='top', pady=3)

    def menu_search(window, value):
        def locate_item(item):
            listbox.delete(0, tk.END)

            if value in OPTIONS[3:5]:
                try:
                    if not evaluate_num([int(item)]):
                        messagebox.showerror('خطا', 'ورودی منفی است')
                        return
                except ValueError:
                    messagebox.showerror('خطا', 'عدم توانایی در پردازش عدد')
                    return
            elif value == OPTIONS[0]:
                item = item.strip()
                match evaluate_code(item):
                    case 0: messagebox.showerror('خطا', 'کد دارای طول نادرست است'); return
                    case 1: messagebox.showerror('خطا', 'بخش اول کد نادرست است');   return
                    case 2: messagebox.showerror('خطا', 'بخش دوم کد نادرست است');   return

            if value == OPTIONS[5]:
                CHECKVAL = 'min_stock'
            else:
                CHECKVAL = value

            productlist = []

            for i in products:
                if item in str(i[CHECKVAL]):
                    productlist.append(i.code+' | '+i.name+' | '+str(i.price)+' | '+i.category+' | '+str(i.stock)+' | '+str(i.min_stock))

            if productlist == []:
                messagebox.showwarning('خطا', 'کالایی یافت نشد')
                return

            for i in productlist:
                listbox.insert(tk.END, i)
                    
        if value != DEFAULT_TEXT:
            window.destroy()

            root    = Window('جست و جوی پیشرفته کالا', "310x240", (False, False))
            lbltext = f"Enter part of the {value} in the field below:"
            entvar  = tk.StringVar(root)

            tk.Label(root, text=lbltext).pack(side='top')
            tk.Entry(root, width=20, textvariable=entvar).pack(side='top')

            listbox = tk.Listbox(root, width=250, height=8)
            listbox.pack(side='top', pady=3)

            tk.Button(root, text='جست و جو', width=10, command=lambda:locate_item(entvar.get())).pack(side='top', pady=3)
            tk.Button(root, text='قبلی', width=10, command=lambda:menu_search_type(root)).pack(side='top', pady=3)

    menu_search_type(None)

def save_data():
    """saves data into some files"""
    with open("user.txt", "+w", encoding='utf-8') as file:
        file.write(str(mycredits))

    with open("data.json", "+w", encoding='utf-8') as file:
        product_dict = {}

        for i in products:
            if i != DEFAULT_PRODUCT:
                product_dict[i.code] = i.getdict()
        file.write(js.dumps(product_dict))

def load_data():
    """loads data from files"""
    if os.path.exists("user.txt"):
        with open("user.txt", "+r", encoding='utf-8') as file:
            global mycredits
            mycredits = int(file.readline())
    else:
        print('<warning> user.txt does not exist.')

    if os.path.exists("data.json"):
        with open("data.json", "+r", encoding='utf-8') as file:
            jsonlist = js.loads(file.read())
        
            for i in jsonlist: # i is the product's code
                if jsonlist[i]["perishable"]:
                    products.append(PerishableProduct(i, jsonlist[i]['name'], jsonlist[i]['category'],
                                                      jsonlist[i]['price'], jsonlist[i]['stock'], jsonlist[i]['min_stock'],
                                                      jsonlist[i]['exp_date']))
                else:
                    products.append(Product(i, jsonlist[i]['name'], jsonlist[i]['category'],
                                            jsonlist[i]['price'], jsonlist[i]['stock'], jsonlist[i]['min_stock']))
    else:
        print('<warning> data.json does not exist.')
