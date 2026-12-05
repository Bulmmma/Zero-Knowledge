import hashlib
import os
import secrets
import string
import tkinter as tk
from tkinter import messagebox, simpledialog

clear_timer = None


def handle_paste(event):

  if (event.state & 0x4) and event.keycode == 86:
    try:
      widget = root.focus_get()
      if widget:
        widget.insert(tk.INSERT, root.clipboard_get())
        return "break"
    except tk.TclError:
      pass



def copy_res():
  global clear_timer
  password = result_entry.get()

  if password:
    root.clipboard_clear()
    root.clipboard_append(password)
    root.update()
    status.config(
        text="● Пароль скопирован! Очистка через 20 сек.", fg="#28a745"
    )

    if clear_timer is not None:
      root.after_cancel(clear_timer)

    clear_timer = root.after(20000, clear_clipboard, password)
  else:
    status.config(text="✕ Вы еще не создали пароль!", fg="#FF0000")



def clear_clipboard(expected_password):
  try:

    if root.clipboard_get() == expected_password:
      root.clipboard_clear()
      root.clipboard_append("")
      root.update()
      status.config(
          text="● Буфер обмена очищен в целях безопасности.", fg="#000080"
      )
  except tk.TclError:
    pass



def show_salt():
  global clear_timer
  salt = get_or_create_salt()


  root.clipboard_clear()
  root.clipboard_append(salt)
  root.update()

  status.config(text="● Соль скопирована! Очистка через 20 сек.", fg="#28a745")


  if clear_timer is not None:
    root.after_cancel(clear_timer)
  clear_timer = root.after(20000, clear_clipboard, salt)


  messagebox.showinfo(
      "Ваша секретная соль",
      "Ключ автоматически скопирован в буфер обмена!\nСохраните его в"
      f" надежном месте:\n\n{salt}",
  )



def update_salt():
  new_salt = simpledialog.askstring(
      "Новая соль", "Вставьте вашу соль и нажмите ОК:"
  )

  if new_salt and new_salt.strip():
    with open(SALT_FILE, "w", encoding="utf-8") as f:
      f.write(new_salt.strip())
    status.config(text="● Соль успешно перезаписана!", fg="#28a745")


SALT_DIR = os.path.join(
    os.path.expanduser("~"), "AppData", "Local", "ZeroPassGen"
)
os.makedirs(SALT_DIR, exist_ok=True)
SALT_FILE = os.path.join(SALT_DIR, "user_salt.txt")



def get_or_create_salt():

  if os.path.exists(SALT_FILE):
    with open(SALT_FILE, "r", encoding="utf-8") as f:
      salt = f.read().strip()
      if salt:
        return salt

  new_salt = secrets.token_hex(16)
  with open(SALT_FILE, "w", encoding="utf-8") as f:
    f.write(new_salt)

  return new_salt

def generate_password():
  length = 16
  clean_service = service.get().strip().lower()
  raw_kod = kod_word.get()

  if not raw_kod or not clean_service:
    messagebox.showwarning("Внимание", "Заполните оба поля!")
    return

  user_salt = get_or_create_salt()

  password_bytes = raw_kod.encode("utf-8")
  salt_bytes = f"{user_salt}_{clean_service}".encode("utf-8")

  raw_hash = hashlib.pbkdf2_hmac(
      "sha256",
      password_bytes,
      salt_bytes,
      150_000,
      dklen=64,
  )


  big_number = int.from_bytes(raw_hash, "big")


  upper = string.ascii_uppercase
  lower = string.ascii_lowercase
  digits = string.digits
  special = "!@#$%^&*"
  all_chars = upper + lower + digits + special

  password_chars = []
  for group in (upper, lower, digits, special):
    big_number, index = divmod(big_number, len(group))
    password_chars.append(group[index])

  while len(password_chars) < length:
    big_number, index = divmod(big_number, len(all_chars))
    password_chars.append(all_chars[index])

  for i in range(len(password_chars) - 1, 0, -1):
    big_number, swap_index = divmod(big_number, i + 1)
    password_chars[i], password_chars[swap_index] = (
        password_chars[swap_index],
        password_chars[i],
    )

  final_password = "".join(password_chars)

  result_entry.config(state="normal")
  result_entry.delete(0, tk.END)
  result_entry.insert(0, final_password)
  result_entry.config(state="readonly")

  status.config(text="● Пароль успешно сгенерирован!", fg="#28a745")

def replacement_stars():
  if kod_word.cget("show") == "*":
    kod_word.config(show="")
    stars_btn.config(text="👁")
  else:
    kod_word.config(show="*")
    stars_btn.config(text="🔒")

root = tk.Tk()
root.title("Генератор паролей нулевого разглашения")
root.geometry("560x450")
root.resizable(False, False)
root.configure(bg="#f8f9fa")

lbl_font = ("Arial", 10, "bold")
entry_font = ("Arial", 11)

tk.Label(
    root,
    text="1.Название сайта(google,vk):",
    font=lbl_font,
    bg="#f8f9fa",
    fg="#000080",
).pack(anchor="w", padx=20, pady=(20, 3))
service = tk.Entry(root, font=entry_font, bg="#f8f9fa", bd=1, relief="solid")
service.pack(fill="x", padx=25, ipady=3, pady=(0, 1))

result_frame = tk.Frame(root, bg="#f8f9fa")
result_frame.pack(fill="x", padx=25, pady=(0, 1))

tk.Label(
    result_frame,
    text="2.Кодовое слово(придумайте сами):",
    font=lbl_font,
    bg="#f8f9fa",
    fg="#000080",
).pack(anchor="w", pady=(20, 3))
kod_word = tk.Entry(
    result_frame, show="*", font=entry_font, bg="#f8f9fa", bd=1, relief="solid"
)
kod_word.pack(side="left", fill="x", ipady=3, expand=True)

stars_btn = tk.Button(
    result_frame,
    text="🔒",
    font=("Arial", 11),
    bg="#4169E1",
    fg="white",
    bd=1,
    cursor="hand2",
    command=replacement_stars,
)
stars_btn.pack(side="right", ipady=0, padx=(5, 0), ipadx=7)


gen_btn = tk.Button(
    root,
    text="Генерация пароля",
    font=("Ariel", 12, "bold"),
    bg="#0000FF",
    fg="white",
    command=generate_password,
    cursor="hand2",
)
gen_btn.pack(fill="x", padx=25, ipady=3, pady=(15, 5))

result_frame = tk.Frame(root, bg="#f8f9fa")
result_frame.pack(fill="x", padx=25, pady=(15, 20))

result_entry = tk.Entry(
    result_frame,
    font=lbl_font,
    justify="center",
    state="readonly",
    bg="#f8f9fa",
    bd=1,
    relief="solid",
)
result_entry.pack(side="left", fill="x", ipady=7, expand=True)

copy_btn = tk.Button(
    result_frame,
    text="Копировать",
    font=("Arial", 10),
    bg="#6c757d",
    fg="white",
    bd=0,
    cursor="hand2",
    command=copy_res,
)

copy_btn.pack(side="right", padx=(10, 0), ipady=5, ipadx=10)
salt_btn = tk.Button(
    root,
    text="Показать соль (для резервной копии)",
    font=("Arial", 9),
    bg="#e9ecef",
    fg="#333333",
    bd=1,
    cursor="hand2",
    command=show_salt,
)
salt_btn.pack(pady=(0, 10))

status = tk.Label(
    root, text="Ожидание ввода...", font=lbl_font, bg="#f8f9fa", fg="#000080"
)
status.pack(side="bottom", padx=20, pady=(0, 20))
salt_frame = tk.Frame(root, bg="#f8f9fa")
salt_frame.pack(pady=(0, 10))

edit_salt_btn = tk.Button(
    salt_frame,
    text="Перезаписать соль",
    font=("Arial", 9),
    bg="#e9ecef",
    fg="#333333",
    bd=1,
    cursor="hand2",
    command=update_salt,
)
edit_salt_btn.pack(side="left", padx=5, ipadx=10)

root.bind_all("<KeyPress>", handle_paste)

get_or_create_salt()

root.mainloop()
