from abc import ABC, abstractmethod
from enum import Enum, auto


class OrderStatus(Enum):
    NEW = auto()
    IN_PREP = auto()
    READY = auto()
    SERVED = auto()
    CLOSED = auto()


class Staff(ABC):
    def __init__(self, staff_id, name, age):
        self.staff_id = staff_id
        self.name = name
        self.age = age

    @abstractmethod
    def role(self):
        pass


class Chef(Staff):
    def role(self):
        return "chef"

    def prepare(self, order_item):
        order_item.prepared_by = self
        order_item.prepared = True


class Bartender(Staff):
    def role(self):
        return "bartender"

    def prepare(self, order_item):
        order_item.prepared_by = self
        order_item.prepared = True


class Waiter(Staff):
    def __init__(self, staff_id, name, age, section):
        super().__init__(staff_id, name, age)
        self.section = section

    def role(self):
        return "waiter"

    def take_order(self, table, items):
        order = Order(taken_by=self, table=table)
        for item in items:
            order.add_item(item)
        table.orders.append(order)
        return order

    def send_to_station(self, order, kitchen, bar):
        order.status = OrderStatus.IN_PREP
        for item in order.items:
            if isinstance(item.menu_item, Dish):
                chef = kitchen.assign(item)
                chef.prepare(item)
            elif isinstance(item.menu_item, Beverage):
                bartender = bar.assign(item)
                bartender.prepare(item)
        order.status = OrderStatus.READY

    def serve_order(self, order):
        order.status = OrderStatus.SERVED

    def present_bill(self, order):
        return Bill(order)


class Station(ABC):
    def __init__(self, name):
        self.name = name
        self.staff = []

    def add_staff(self, staff_member):
        self.staff.append(staff_member)

    @abstractmethod
    def assign(self, order_item):
        pass

    # Метод для приготовления сразу нескольких позиций
    def prepare_all(self, order_items):
        for item in order_items:
            self.assign(item).prepare(item)


class Kitchen(Station):
    def assign(self, order_item):
        return self.staff[0] if self.staff else None


class Bar(Station):
    def assign(self, order_item):
        return self.staff[0] if self.staff else None


class MenuItem(ABC):
    def __init__(self, name, price):
        self.name = name
        self.price = price

    @abstractmethod
    def category(self):
        pass


class Dish(MenuItem):
    def category(self):
        return "Dish"


class Beverage(MenuItem):
    def category(self):
        return "Beverage"


class Table:
    def __init__(self, table_number):
        self.table_number = table_number
        self.orders = []


class OrderItem:
    def __init__(self, menu_item, quantity=1, notes=''):
        self.menu_item = menu_item
        self.quantity = quantity
        self.notes = notes
        self.prepared_by = None
        self.prepared = False

    def total_price(self):
        return self.menu_item.price * self.quantity


class Order:
    def __init__(self, taken_by, table):
        self.taken_by = taken_by
        self.table = table
        self.items = []
        self.status = OrderStatus.NEW

    def add_item(self, order_item):
        self.items.append(order_item)

    def total(self):
        return sum(item.total_price() for item in self.items)

    def close(self):
        self.status = OrderStatus.CLOSED


class Bill:
    def __init__(self, order, tax=0.05, tip=0.05):
        self.order = order
        self.tax = tax
        self.tip = tip
        self.payment_status = False

    def total_with_tips(self):
        base = self.order.total()
        tax_value = self.tax * base
        tip_value = self.tip * base
        return base + tax_value + tip_value

    # Оплата с проверкой достаточности средств, возвращает сдачу
    def pay(self, amount):
        total = self.total_with_tips()
        if amount < total:
            raise ValueError("Недостаточно средств для оплаты")
        self.payment_status = True
        self.order.close()
        return round(amount - total, 2)  # сдача


class Restaurant:
    def __init__(self):
        self.menu_items = []
        self.tables = []
        self.staff = []
        self.stations = {"kitchen": Kitchen("Kitchen"), "bar": Bar("Bar")}

    def add_menu_item(self, item):
        self.menu_items.append(item)

    def add_table(self, table):
        self.tables.append(table)

    def add_staff(self, staff_member):
        self.staff.append(staff_member)
        if isinstance(staff_member, Chef):
            self.stations["kitchen"].add_staff(staff_member)
        elif isinstance(staff_member, Bartender):
            self.stations["bar"].add_staff(staff_member)


# Проверка

# Создание ресторана
restaurant = Restaurant()

# Добавление персонала
chef1 = Chef(1, "Иван", 30)
bartender1 = Bartender(2, "Василий", 28)
waiter1 = Waiter(3, "Анна", 25, "Терраса")

restaurant.add_staff(chef1)
restaurant.add_staff(bartender1)
restaurant.add_staff(waiter1)

# Добавление стола
table1 = Table(1)
restaurant.add_table(table1)

# Добавление меню
steak = Dish("Стейк", 20)
salad = Dish("Салат Цезарь", 10)
wine = Beverage("Вино", 5)
coffee = Beverage("Кофе", 3)

restaurant.add_menu_item(steak)
restaurant.add_menu_item(salad)
restaurant.add_menu_item(wine)
restaurant.add_menu_item(coffee)

# Создание заказа
order_items = [
    OrderItem(steak, 2),
    OrderItem(salad, 1),
    OrderItem(wine, 3),
    OrderItem(coffee, 2)
]

# Официант принимает заказ
order = waiter1.take_order(table1, order_items)

# Отправка на кухню и бар
waiter1.send_to_station(order, restaurant.stations["kitchen"], restaurant.stations["bar"])

# Подавание заказа
waiter1.serve_order(order)

# Выставление счёта
bill = waiter1.present_bill(order)

# Оплата
change = bill.pay(100)


# Статус заказа
print(order.status)  # должно быть OrderStatus.CLOSED
# Сдача
print(change)        # сдача после оплаты
# Общая стоимость с налогом и чаевыми
print(bill.total_with_tips())
# Кто приготовил позиции
for item in order.items:
    print(item.menu_item.name, "-", item.prepared_by.name if item.prepared_by else "Не приготовлено")
