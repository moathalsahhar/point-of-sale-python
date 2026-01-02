# POS System - Console Application (No Framework)
# Student: Moath Jawad AlSahhar (120220602)

from dataclasses import dataclass
from typing import List, Optional


@dataclass
class User:
    user_id: int
    username: str
    password: str
    role: str  # "Admin" or "Cashier"

    def check_password(self, pw: str) -> bool:
        return self.password == pw


@dataclass
class Product:
    product_id: str
    name: str
    price: float
    stock: int


@dataclass
class SaleItem:
    product: Product
    quantity: int

    def subtotal(self) -> float:
        return self.product.price * self.quantity


class Sale:
    def __init__(self) -> None:
        self.items: List[SaleItem] = []

    def add_item(self, product: Product, qty: int) -> None:
        self.items.append(SaleItem(product, qty))

    def total(self) -> float:
        return sum(item.subtotal() for item in self.items)


class AuthService:
    def __init__(self, users: List[User]) -> None:
        self.users = users

    def validate(self, username: str, password: str) -> Optional[User]:
        for u in self.users:
            if u.username == username and u.check_password(password):
                return u
        return None


class ProductCatalog:
    def __init__(self, products: List[Product]) -> None:
        self.products = products

    def add_product(self, p: Product) -> None:
        self.products.append(p)

    def get_product(self, product_id: str) -> Optional[Product]:
        for p in self.products:
            if p.product_id == product_id:
                return p
        return None

    def list_products(self) -> None:
        print("\n--- Products ---")
        print("ID\tName\t\tPrice\tStock")
        for p in self.products:
            print(f"{p.product_id}\t{p.name:<12}\t{p.price:.2f}\t{p.stock}")
        print("----------------\n")


class Receipt:
    @staticmethod
    def generate(sale: Sale) -> str:
        lines = []
        lines.append("========= RECEIPT =========")
        for item in sale.items:
            lines.append(f"{item.product.name} x{item.quantity} = {item.subtotal():.2f}")
        lines.append("---------------------------")
        lines.append(f"TOTAL = {sale.total():.2f}")
        lines.append("===========================")
        return "\n".join(lines)


class POSSystem:
    def __init__(self, auth: AuthService, catalog: ProductCatalog) -> None:
        self.auth = auth
        self.catalog = catalog
        self.current_user: Optional[User] = None

    def login(self) -> None:
        print("\n=== Login ===")
        username = input("Username: ").strip()
        password = input("Password: ").strip()

        user = self.auth.validate(username, password)
        if user:
            self.current_user = user
            print(f"\nLogin successful. Role: {user.role}\n")
        else:
            print("\nInvalid username or password.\n")

    def add_product(self) -> None:
        if not self.current_user or self.current_user.role != "Admin":
            print("Access denied (Admin only).")
            return

        print("\n=== Add Product ===")
        pid = input("Product ID: ").strip()
        name = input("Name: ").strip()
        try:
            price = float(input("Price: ").strip())
            stock = int(input("Stock: ").strip())
        except ValueError:
            print("Invalid input. Price must be number and stock must be integer.")
            return

        if self.catalog.get_product(pid):
            print("Product ID already exists.")
            return

        self.catalog.add_product(Product(pid, name, price, stock))
        print("Product added successfully.\n")

    def make_sale(self) -> None:
        if not self.current_user or self.current_user.role != "Cashier":
            print("Access denied (Cashier only).")
            return

        sale = Sale()
        print("\n=== Make Sale ===")
        while True:
            self.catalog.list_products()
            pid = input("Enter Product ID (or 'done' to finish): ").strip().lower()
            if pid == "done":
                break

            product = self.catalog.get_product(pid)
            if not product:
                print("Product not found.\n")
                continue

            try:
                qty = int(input("Quantity: ").strip())
            except ValueError:
                print("Invalid quantity.\n")
                continue

            if qty <= 0:
                print("Quantity must be > 0.\n")
                continue

            if qty > product.stock:
                print("Not enough stock.\n")
                continue

            product.stock -= qty
            sale.add_item(product, qty)
            print("Item added.\n")

        if not sale.items:
            print("No items in sale. Cancelled.\n")
            return

        confirm = input(f"Total = {sale.total():.2f}. Confirm sale? (y/n): ").strip().lower()
        if confirm != "y":
            print("Sale cancelled.\n")
            return

        receipt_text = Receipt.generate(sale)
        print("\n" + receipt_text + "\n")

    def show_menu(self) -> None:
        if not self.current_user:
            print("Please login first.")
            return

        while True:
            if self.current_user.role == "Admin":
                print("=== Admin Menu ===")
                print("1) Add Product")
                print("2) View Products")
                print("3) Logout")
                choice = input("Choose: ").strip()

                if choice == "1":
                    self.add_product()
                elif choice == "2":
                    self.catalog.list_products()
                elif choice == "3":
                    self.current_user = None
                    print("Logged out.\n")
                    break
                else:
                    print("Invalid choice.\n")

            elif self.current_user.role == "Cashier":
                print("=== Cashier Menu ===")
                print("1) Make Sale")
                print("2) View Products")
                print("3) Logout")
                choice = input("Choose: ").strip()

                if choice == "1":
                    self.make_sale()
                elif choice == "2":
                    self.catalog.list_products()
                elif choice == "3":
                    self.current_user = None
                    print("Logged out.\n")
                    break
                else:
                    print("Invalid choice.\n")


def main():
    users = [
        User(1, "admin", "admin123", "Admin"),
        User(2, "cashier", "cashier123", "Cashier"),
    ]

    products = [
        Product("p1", "Milk", 5.0, 20),
        Product("p2", "Bread", 2.5, 30),
        Product("p3", "Rice", 10.0, 15),
    ]

    auth = AuthService(users)
    catalog = ProductCatalog(products)
    system = POSSystem(auth, catalog)

    print("===== POS System =====")
    while True:
        print("1) Login")
        print("2) Exit")
        c = input("Choose: ").strip()

        if c == "1":
            system.login()
            if system.current_user:
                system.show_menu()
        elif c == "2":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.\n")


if __name__ == "__main__":
    main()
