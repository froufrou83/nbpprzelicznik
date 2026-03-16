import customtkinter as ctk
import requests
import threading
from tkinter import messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class CurrencyConverterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Przelicznik Walut Online - NBP")
        self.geometry("500x400")
        self.api_url = "http://api.nbp.pl/api/exchangerates/tables/A/?format=json"

        self.currency_var = ctk.StringVar(value="USD")
        self.result_label = None
        self.date_label = None
        self.amount_entry = None
        self.option_menu = None

        self.setup_ui()
        self.load_currencies()

    def setup_ui(self):
        title_label = ctk.CTkLabel(self, text="Przelicznik Walut", font=ctk.CTkFont(size=20, weight="bold"))
        title_label.pack(pady=20)

        amount_frame = ctk.CTkFrame(self)
        amount_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(amount_frame, text="Kwota w PLN:").pack(pady=5)
        self.amount_entry = ctk.CTkEntry(amount_frame, placeholder_text="Wpisz kwotę, np. 100.0")
        self.amount_entry.pack(pady=5)

        currency_frame = ctk.CTkFrame(self)
        currency_frame.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(currency_frame, text="Waluta docelowa:").pack(pady=5)
        self.option_menu = ctk.CTkOptionMenu(currency_frame, variable=self.currency_var, command=self.on_currency_change)
        self.option_menu.pack(pady=5)

        self.convert_btn = ctk.CTkButton(self, text="Pobierz kurs i przelicz", command=self.start_fetch, height=40, font=ctk.CTkFont(size=14))
        self.convert_btn.pack(pady=20)

        self.result_label = ctk.CTkLabel(self, text="Wciśnij przycisk aby przeliczyć", font=ctk.CTkFont(size=18, weight="bold"))
        self.result_label.pack(pady=10)

        self.date_label = ctk.CTkLabel(self, text="")
        self.date_label.pack(pady=5)

    def load_currencies(self):
        def fetch():
            try:
                response = requests.get(self.api_url, timeout=10)
                data = response.json()
                codes = [rate['code'] for rate in data[0]['rates']]
                self.after(0, lambda: self.option_menu.configure(values=codes))
            except:
                fallback = ["USD", "EUR", "GBP", "CHF", "CAD"]
                self.after(0, lambda: self.option_menu.configure(values=fallback))

        threading.Thread(target=fetch, daemon=True).start()

    def on_currency_change(self, choice):
        pass

    def start_fetch(self):
        if not self.amount_entry.get().strip():
            messagebox.showerror("Błąd", "Wpisz kwotę w PLN")
            return
        threading.Thread(target=self.fetch_and_convert, daemon=True).start()

    def fetch_and_convert(self):
        try:
            response = requests.get(self.api_url, timeout=10)
            response.raise_for_status()
            data = response.json()
            rates = data[0]['rates']
            currency = self.currency_var.get()
            
            rate_item = next((x for x in rates if x['code'] == currency), None)
            if not rate_item:
                raise ValueError("Waluta nie znaleziona")
            
            rate = rate_item['mid']
            amount = float(self.amount_entry.get())
            result = amount / rate
            
            effective_date = data[0].get('effectiveDate', 'N/A')
            result_text = f"{result:.2f} {currency}"
            date_text = f"Ostatnia aktualizacja: {effective_date}"
            
            self.after(0, lambda: self.update_ui(result_text, date_text))
            
        except ValueError as ve:
            error_msg = "Błąd: Nieprawidłowa kwota lub waluta"
            self.after(0, lambda: self.update_ui(error_msg, ""))
        except requests.RequestException:
            error_msg = "Błąd: Brak połączenia z NBP."
            self.after(0, lambda: self.update_ui(error_msg, ""))
        except Exception as e:
            error_msg = f"Błąd: {str(e)[:50]}"
            self.after(0, lambda: self.update_ui(error_msg, ""))

    def update_ui(self, result_text, date_text):
        self.result_label.configure(text=result_text)
        self.date_label.configure(text=date_text)
        self.convert_btn.configure(state="normal")

if __name__ == "__main__":
    app = CurrencyConverterApp()
    app.mainloop()

