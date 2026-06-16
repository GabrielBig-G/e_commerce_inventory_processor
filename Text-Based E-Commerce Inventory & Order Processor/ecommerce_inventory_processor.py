import re
import os
import json
from datetime import datetime


# All the products available for sale
inventory_db = {

    "PROD_10": {
        "name": "Mechanical Keyboard",
        "price": 89.99,
        "stock": 12
    },

    "PROD_20": {
        "name": "Optical Gaming Mouse",
        "price": 45.50,
        "stock": 25
    },

    "PROD_30": {
        "name": "USB-C Hub",
        "price": 34.99,
        "stock": 15
    }
}

# Stores available discounts
discounts = {

    "SAVE10": 0.10,

    "SAVE20": 0.20,

    "SAVE30": 0.30
}

# Stores products added to the cart
user_cart = {}

# Creates receipts folder
os.makedirs("receipts", exist_ok=True)

# Display What's in stock for sale
def display_inventory():

    print("\n=== ACTIVE COMMERCE COMMODITY INVENTORY ===")

    for product_id, details in inventory_db.items():

        print(
            f"[{product_id}] "
            f"{details['name']} | "
            f"Price: ${details['price']:.2f} | "
            f"Stock: {details['stock']}"
        )

# Checks if the email is in a valid format using regex
def validate_email(email):

    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if re.match(pattern, email):

        return True

    else:

        return False
    
# Add items to the cart
def add_to_cart():

    # Ask the user for the product ID
    product_id = input("Enter Product ID: ").upper()

    # Check if the product exists
    if product_id not in inventory_db:
        print("Product not found.")
        return

    try:
        # Ask for quantity
        quantity = int(input("Enter quantity: ")
        )

    except ValueError:
        print("Please enter a valid number.")
        return

    # Making sure quantity is more than 0
    if quantity <= 0:
        print("Quantity must be greater than 0.")
        return

    # Get current quantity already in cart
    current_quantity = user_cart.get(product_id, 0)

    # Calculate total quantity requested
    total_quantity = (current_quantity + quantity)

    # Check stock availability
    if (total_quantity > inventory_db[product_id]["stock"]):
        print("Not enough stock available.")
        return

    # Adding product to the cart
    user_cart[product_id] = total_quantity
    print(f"{quantity} unit(s) added to cart.")

# Removing items from the cart    
def remove_from_cart():

    # Check if cart is empty
    if not user_cart:
        print("Your cart is empty.")
        return

    product_id = input("Enter Product ID to remove: ").upper()

    # Check if product exists in cart
    if product_id not in user_cart:
        print( "Product not found in cart.")
        return

    try:
        quantity = int(input("Enter quantity to remove: "))

    except ValueError:
        print("Please enter a valid number.")
        return

    # Remove entire item
    if quantity >= user_cart[product_id]:

        del user_cart[product_id]

        print("Item removed from cart.")

    else:

        # Reduce quantity
        user_cart[product_id] -= quantity

        print("Cart updated.")

# Display the contents of the cart and the current total
def display_cart():

    # Check if cart is empty
    if not user_cart:
        print("\nCart is empty.")
        return

    print("\n YOUR CART ")

    subtotal = 0

    # Loop through cart items
    for product_id, quantity in user_cart.items():

        product = inventory_db[product_id]

        item_total = (product["price"] * quantity)

        subtotal += item_total

        print(
            f"{product['name']} | "
            f"Qty: {quantity} | "
            f"${item_total:.2f}"
        )

    print(
        f"\nCurrent Total: "
        f"${subtotal:.2f}"
    )
    
# Calculate subtotal, discount, and final total based on the cart contents and coupon code
def calculate_totals(coupon_code):

    # Start subtotal at 0
    subtotal = 0

    # Add the cost of each item in the cart
    for product_id, quantity in user_cart.items():

        price = inventory_db[product_id]["price"]

        subtotal += price * quantity

    # Default discount is 0%
    discount_rate = 0

    # Check if coupon exists
    if coupon_code in discounts:

        discount_rate = discounts[coupon_code]

    # Calculate discount amount
    discount = subtotal * discount_rate

    # Calculate final amount to pay
    final_total = subtotal - discount

    return subtotal, discount, final_total


def generate_text_invoice(email, coupon_code, subtotal, discount, final_total):

    # Create unique filename using date and time
    filename = (
        "receipts/invoice_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".txt"
    )

    # Open file for writing
    with open(filename, "w") as file:

        file.write(
            "E-COMMERCE TRANSACTION LEDGER\n"
        )

        file.write(
            "=" * 40 + "\n"
        )

        file.write(
            f"Customer: {email}\n"
        )

        file.write(
            f"Date: {datetime.now()}\n\n"
        )

        # Write purchased items
        for product_id, quantity in user_cart.items():

            product = inventory_db[product_id]

            file.write(
                f"{product['name']} "
                f"x {quantity} "
                f"= ${product['price'] * quantity:.2f}\n"
            )

        file.write("\n")

        file.write(
            f"Subtotal: ${subtotal:.2f}\n"
        )

        file.write(
            f"Discount: -${discount:.2f}\n"
        )

        file.write(
            f"Final Total: ${final_total:.2f}\n"
        )

    print(
        f"Text receipt saved: {filename}"
    )

# Generate a JSON invoice with all transaction details, including customer info, purchased items, and totals
def generate_json_invoice(email, coupon_code, subtotal, discount, final_total):

    # Create unique filename
    filename = (
        "receipts/invoice_"
        + datetime.now().strftime("%Y%m%d_%H%M%S")
        + ".json"
    )

    invoice = {

        "customer": email,

        "coupon": coupon_code,

        "subtotal": subtotal,

        "discount": discount,

        "final_total": final_total,

        "items": []
    }

    # Add purchased items
    for product_id, quantity in user_cart.items():

        product = inventory_db[product_id]

        invoice["items"].append({

            "product_id": product_id,

            "name": product["name"],

            "quantity": quantity,

            "price": product["price"]
        })

    # Save JSON file
    with open(filename, "w") as file:

        json.dump(
            invoice,
            file,
            indent=4
        )

    print(f"JSON receipt saved: {filename}")

# Process the checkout by validating email, applying discounts, updating inventory, and generating receipts
def checkout():

    # Make sure cart isn't empty
    if not user_cart:
        print("Your cart is empty.")
        return False

    # Keep asking until a valid email is entered
    while True:

        email = input("Enter your email: ")

        if validate_email(email):
            break

        print("Invalid email format.")

    # Get coupon code
    coupon_code = input("Enter coupon code (or press Enter to skip): ").upper()

    # Check if coupon is valid
    if coupon_code:

        if coupon_code in discounts:

            print("Coupon applied successfully.")

        else:
            print("Invalid coupon code.")

            coupon_code = ""

    # Calculate totals
    subtotal, discount, final_total = calculate_totals(coupon_code)

    # Update inventory stock
    for product_id, quantity in user_cart.items():

        inventory_db[product_id]["stock"] -= quantity

    # Generate receipts
    generate_text_invoice(
        email,
        coupon_code,
        subtotal,
        discount,
        final_total
    )

    generate_json_invoice(
        email,
        coupon_code,
        subtotal,
        discount,
        final_total
    )

    # Display final amount
    print(
        f"\nFinal Amount: ${final_total:.2f}"
    )

    # Empty the cart
    user_cart.clear()

    print(
        "Checkout completed successfully."
    )

    return True

# Main function to run the program and handle user interactions
def main():

    print("Welcome to Gabriel E-Commerce Inventory System!")

    while True:

        display_inventory()

        display_cart()

        print("\nChoose an option:")
        print("1. Add Item")
        print("2. Remove Item")
        print("3. Checkout")
        print("4. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":

            add_to_cart()

        elif choice == "2":

            remove_from_cart()

        elif choice == "3":

            completed = checkout()

            if completed:

                print(
                    "\nThank you for shopping with us!"
                )

                break

        elif choice == "4":

            print("Exiting program...")

            break

        else:

            print(
                "Invalid choice. Please try again."
            )

if __name__ == "__main__":

    main()