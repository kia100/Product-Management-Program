import tkinter as tk
from store import *

###########################
#        CONSTANTS        #
###########################

CONST_FONT  = ("New Times Roman", 15)
LOC_BUTTONS = ["افزودن کالا", "نمایش تمام کالاها", "جست‌وجوی کالا",
               "ویرایش اطلاعات کالا", "حذف کالا", " ثبت فروش",
               "گزارش کالاهای کم‌موجود", "گزارش ارزش موجودی انبا",
               "ذخیره اطلاعات", "تحلیل و جست‌وجوی پیشرفته", "خروج"]

CONST_FUNCTIONS = {"افزودن کالا": lambda: add_product(),
                  "نمایش تمام کالاها": lambda: show_products(),
                  "جست‌وجوی کالا": lambda: search_product(),
                  "ویرایش اطلاعات کالا": lambda: update_product(),
                  "حذف کالا": lambda: delete_product(),
                  " ثبت فروش": lambda: sell_product(),
                  "گزارش کالاهای کم‌موجود": lambda: low_stock_report(),
                  "گزارش ارزش موجودی انبا": lambda: inventory_value_report(),
                  "ذخیره اطلاعات": lambda: save_data(),
                  "تحلیل و جست‌وجوی پیشرفته": lambda: advanced_search(),
                  "خروج": lambda: quit()}

###########################
#        FUNCTIONS        #
###########################

def quit():
    window.destroy()
    save_data()

# Main function
def main():
    find_correct_code("ABC123457Tyu9ABD45678fty") # test
    load_data()

    global window
    window = tk.Tk()

    window.title("نرم افزار مدیریت فروشگاه")
    window.geometry("325x550")
    window.resizable(False, False)

    tk.Label(window, text="لطفا از گزینه های زیر انتخاب کنید", font=CONST_FONT).pack(side="top")

    for i in LOC_BUTTONS:
        tk.Button(window, text=i, font=CONST_FONT, width=20, command=CONST_FUNCTIONS[i]).pack(side="top", pady=3)

    window.mainloop()

main()
