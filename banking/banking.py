import sqlite3
import sys
from random import randint

conn = sqlite3.connect('card.s3db')
cur = conn.cursor()

cur.execute("""
    CREATE TABLE IF NOT EXISTS card (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        number TEXT,
        pin TEXT,
        balance INTEGER DEFAULT 0
    )
""")
conn.commit()


def luhn_check_digit(number_without_checksum):
    digits = [int(x) for x in number_without_checksum]
    for i in range(0, len(digits), 2):
        digits[i] *= 2
        if digits[i] > 9:
            digits[i] -= 9
    return str((10 - sum(digits) % 10) % 10)


def is_valid_luhn(card_number):
    return card_number[-1] == luhn_check_digit(card_number[:-1])


def generate_card_number():
    while True:
        account_identifier = f"{randint(0, 999999999):09d}"
        base_number = "400000" + account_identifier
        card_number = base_number + luhn_check_digit(base_number)

        res = cur.execute('SELECT id FROM card WHERE number = ?', (card_number,))
        if not res.fetchone():
            return card_number


def create_account():
    number = generate_card_number()
    pin = f"{randint(0, 9999):04d}"

    cur.execute('INSERT INTO card (number, pin) VALUES (?, ?)', (number, pin))
    conn.commit()

    print('\nYour card has been created')
    print('Your card number:')
    print(number)
    print('Your card PIN:')
    print(pin)


def get_balance(card_id):
    res = cur.execute('SELECT balance FROM card WHERE id = ?', (card_id,))
    return res.fetchone()[0]


def add_income(card_id):
    print('\nEnter income:')
    income = int(input())
    cur.execute('UPDATE card SET balance = balance + ? WHERE id = ?', (income, card_id))
    conn.commit()
    print('Income was added!')


def do_transfer(card_id, current_card_number):
    print('\nTransfer')
    print('Enter card number:')
    target_card = input()

    if target_card == current_card_number:
        print("You can't transfer money to the same account!")
        return

    if not is_valid_luhn(target_card):
        print('Probably you made a mistake in the card number. Please try again!')
        return

    res = cur.execute('SELECT id FROM card WHERE number = ?', (target_card,))
    target = res.fetchone()

    if not target:
        print('Such a card does not exist.')
        return

    print('Enter how much money you want to transfer:')
    amount = int(input())

    balance = get_balance(card_id)
    if amount > balance:
        print('Not enough money!')
        return

    target_id = target[0]

    cur.execute('UPDATE card SET balance = balance - ? WHERE id = ?', (amount, card_id))
    cur.execute('UPDATE card SET balance = balance + ? WHERE id = ?', (amount, target_id))
    conn.commit()

    print('Success!')


def close_account(card_id):
    cur.execute('DELETE FROM card WHERE id = ?', (card_id,))
    conn.commit()
    print('\nThe account has been closed!')


def logged_in_menu(card_id, card_number):
    while True:
        print('\n1. Balance')
        print('2. Add income')
        print('3. Do transfer')
        print('4. Close account')
        print('5. Log out')
        print('0. Exit')

        choice = input()

        if choice == '1':
            print(f'\nBalance: {get_balance(card_id)}')
        elif choice == '2':
            add_income(card_id)
        elif choice == '3':
            do_transfer(card_id, card_number)
        elif choice == '4':
            close_account(card_id)
            return
        elif choice == '5':
            print('\nYou have successfully logged out!')
            return
        elif choice == '0':
            print('\nBye!')
            conn.close()
            sys.exit()


def login():
    print('\nEnter your card number:')
    number = input()
    print('Enter your PIN:')
    pin = input()

    res = cur.execute(
        'SELECT id, number FROM card WHERE number = ? AND pin = ?',
        (number, pin)
    ).fetchone()

    if res:
        print('\nYou have successfully logged in!')
        logged_in_menu(res[0], res[1])
    else:
        print('\nWrong card number or PIN!')


def main_menu():
    while True:
        print('\n1. Create an account')
        print('2. Log into account')
        print('0. Exit')

        choice = input()

        if choice == '1':
            create_account()
        elif choice == '2':
            login()
        elif choice == '0':
            print('\nBye!')
            break

    conn.close()


if __name__ == '__main__':
    main_menu()