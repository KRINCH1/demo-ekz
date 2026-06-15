from decimal import Decimal

from django.core.management.base import BaseCommand

from catalog.models import (
    AppUser,
    Category,
    Manufacturer,
    Order,
    OrderItem,
    PickupPoint,
    Product,
    ProductStock,
    Role,
    Size,
    Supplier,
)


class Command(BaseCommand):
    help = "Seeds demo data from the shop.sql dump using Django models."

    def handle(self, *args, **options):
        roles = {
            name: Role.objects.get_or_create(role_name=name)[0]
            for name in ("Администратор", "Менеджер", "Авторизованный клиент", "Гость")
        }

        suppliers = {
            name: Supplier.objects.get_or_create(supplier_name=name)[0]
            for name in ("Kari", "Обувь для вас")
        }

        manufacturers = {
            name: Manufacturer.objects.get_or_create(manufacturer_name=name)[0]
            for name in ("Kari", "Marco Tozzi", "Рос", "Rieker", "Alessio Nesca", "CROSBY")
        }

        categories = {
            name: Category.objects.get_or_create(category_name=name)[0]
            for name in ("Женская обувь", "Мужская обувь")
        }

        sizes = {
            value: Size.objects.get_or_create(size_value=value)[0]
            for value in ("35", "36", "37", "38", "39", "40", "41", "42", "43", "44", "45")
        }
        default_size = sizes["39"]

        users = [
            ("Никифорова Весения Николаевна", "94d5ous@gmail.com", "uzWC67", "Администратор", True, True),
            ("Сазонов Руслан Германович", "uth4iz@mail.com", "2L6KZG", "Администратор", True, True),
            ("Одинцов Серафим Артёмович", "yzls62@outlook.com", "JlFRCZ", "Администратор", True, True),
            ("Степанов Михаил Артёмович", "1diph5e@tutanota.com", "8ntwUp", "Менеджер", False, True),
            ("Ворсин Петр Евгеньевич", "tjde7c@yahoo.com", "YOyhfR", "Менеджер", False, True),
            ("Старикова Елена Павловна", "wpmrc3do@tutanota.com", "RSbvHv", "Менеджер", False, True),
            ("Михайлюк Анна Вячеславовна", "5d4zbu@tutanota.com", "rwVDh9", "Авторизованный клиент", False, False),
            ("Ситдикова Елена Анатольевна", "ptec8ym@yahoo.com", "LdNyos", "Авторизованный клиент", False, False),
            ("Ворсин Петр Евгеньевич", "1qz4kw@mail.com", "gynQMT", "Авторизованный клиент", False, False),
            ("Старикова Елена Павловна", "4np6se@mail.com", "AtnDjr", "Авторизованный клиент", False, False),
        ]
        for full_name, login, password, role_name, is_superuser, is_staff in users:
            user, _ = AppUser.objects.update_or_create(
                login=login,
                defaults={
                    "full_name": full_name,
                    "role": roles[role_name],
                    "is_superuser": is_superuser,
                    "is_staff": is_staff,
                    "is_active": True,
                },
            )
            user.set_password(password)
            user.save()

        pickup_points = [
            ("420151", "Лесной", "Вишневая", "32"),
            ("125061", "Лесной", "Подгорная", "8"),
            ("630370", "Лесной", "Шоссейная", "24"),
            ("400562", "Лесной", "Зеленая", "32"),
            ("614510", "Лесной", "Маяковского", "47"),
            ("410542", "Лесной", "Светлая", "46"),
            ("620839", "Лесной", "Цветочная", "8"),
            ("443890", "Лесной", "Коммунистическая", "1"),
            ("603379", "Лесной", "Спортивная", "46"),
            ("603721", "Лесной", "Гоголя", "41"),
            ("410172", "Лесной", "Северная", "13"),
            ("614611", "Лесной", "Молодежная", "50"),
            ("454311", "Лесной", "Новая", "19"),
            ("660007", "Лесной", "Октябрьская", "19"),
            ("603036", "Лесной", "Садовая", "4"),
            ("394060", "Лесной", "Фрунзе", "43"),
            ("410661", "Лесной", "Школьная", "50"),
            ("625590", "Лесной", "Коммунистическая", "20"),
            ("625683", "Лесной", "8 Марта", None),
            ("450983", "Лесной", "Комсомольская", "26"),
            ("394782", "Лесной", "Чехова", "3"),
            ("603002", "Лесной", "Дзержинского", "28"),
            ("450558", "Лесной", "Набережная", "30"),
            ("344288", "Лесной", "Чехова", "1"),
            ("614164", "Лесной", "Степная", "30"),
            ("394242", "Лесной", "Коммунистическая", "43"),
            ("660540", "Лесной", "Солнечная", "25"),
            ("125837", "Лесной", "Шоссейная", "40"),
            ("125703", "Лесной", "Партизанская", "49"),
            ("625283", "Лесной", "Победы", "46"),
            ("614753", "Лесной", "Полевая", "35"),
            ("426030", "Лесной", "Маяковского", "44"),
            ("450375", "Лесной", "Клубная", "44"),
            ("625560", "Лесной", "Некрасова", "12"),
            ("630201", "Лесной", "Комсомольская", "17"),
            ("190949", "Лесной", "Мичурина", "26"),
        ]
        point_objects = []
        for postal_code, city, street, building in pickup_points:
            point, _ = PickupPoint.objects.get_or_create(
                postal_code=postal_code,
                city=city,
                street=street,
                building=building,
            )
            point_objects.append(point)

        products = [
            ("A112T4", "Ботинки", "шт.", "4990.00", "Kari", "Kari", "Женская обувь", "3", "Женские Ботинки демисезонные kari", "1.jpg"),
            ("F635R4", "Ботинки", "шт.", "3244.00", "Обувь для вас", "Marco Tozzi", "Женская обувь", "2", "Ботинки Marco Tozzi женские демисезонные, размер 39, цвет бежевый", "2.jpg"),
            ("H782T5", "Туфли", "шт.", "4499.00", "Kari", "Kari", "Мужская обувь", "4", "Туфли kari мужские классика MYZ21AW-450A, размер 43, цвет: черный", "3.jpg"),
            ("G783F5", "Ботинки", "шт.", "5900.00", "Kari", "Рос", "Мужская обувь", "2", "Мужские ботинки Рос-Обувь кожаные с натуральным мехом", "4.jpg"),
            ("J384T6", "Ботинки", "шт.", "3800.00", "Обувь для вас", "Rieker", "Мужская обувь", "2", "B3430/14 Полуботинки мужские Rieker", "5.jpg"),
            ("D572U8", "Кроссовки", "шт.", "4100.00", "Обувь для вас", "Рос", "Мужская обувь", "3", "129615-4 Кроссовки мужские", "6.jpg"),
            ("F572H7", "Туфли", "шт.", "2700.00", "Kari", "Marco Tozzi", "Женская обувь", "2", "Туфли Marco Tozzi женские летние, размер 39, цвет черный", "7.jpg"),
            ("D329H3", "Полуботинки", "шт.", "1890.00", "Обувь для вас", "Alessio Nesca", "Женская обувь", "4", "Полуботинки Alessio Nesca женские 3-30797-47, размер 37, цвет: бордовый", "8.jpg"),
            ("B320R5", "Туфли", "шт.", "4300.00", "Kari", "Rieker", "Женская обувь", "2", "Туфли Rieker женские демисезонные, размер 41, цвет коричневый", "9.jpg"),
            ("G432E4", "Туфли", "шт.", "2800.00", "Kari", "Kari", "Женская обувь", "3", "Туфли kari женские TR-YR-413017, размер 37, цвет: черный", "10.jpg"),
            ("S213E3", "Полуботинки", "шт.", "2156.00", "Обувь для вас", "CROSBY", "Мужская обувь", "3", "407700/01-01 Полуботинки мужские CROSBY", None),
            ("E482R4", "Полуботинки", "шт.", "1800.00", "Kari", "Kari", "Женская обувь", "2", "Полуботинки kari женские MYZ20S-149, размер 41, цвет: черный", None),
            ("S634B5", "Кеды", "шт.", "5500.00", "Обувь для вас", "CROSBY", "Мужская обувь", "3", "Кеды Caprice мужские демисезонные, размер 42, цвет черный", None),
            ("K345R4", "Полуботинки", "шт.", "2100.00", "Обувь для вас", "CROSBY", "Мужская обувь", "2", "407700/01-02 Полуботинки мужские CROSBY", None),
            ("O754F4", "Туфли", "шт.", "5400.00", "Обувь для вас", "Rieker", "Женская обувь", "4", "Туфли женские демисезонные Rieker артикул 55073-68/37", None),
            ("G531F4", "Ботинки", "шт.", "6600.00", "Kari", "Kari", "Женская обувь", "12", "Ботинки женские зимние ROMER арт. 893167-01 Черный", None),
            ("J542F5", "Тапочки", "шт.", "500.00", "Kari", "Kari", "Мужская обувь", "13", "Тапочки мужские Арт.70701-55-67син р.41", None),
            ("B431R5", "Ботинки", "шт.", "2700.00", "Обувь для вас", "Rieker", "Мужская обувь", "2", "Мужские кожаные ботинки", None),
            ("P764G4", "Туфли", "шт.", "6800.00", "Kari", "CROSBY", "Женская обувь", "15", "Туфли женские, ARGO, размер 38", None),
            ("C436G5", "Ботинки", "шт.", "10200.00", "Kari", "Alessio Nesca", "Женская обувь", "15", "Ботинки женские, ARGO, размер 40", None),
            ("F427R5", "Ботинки", "шт.", "11800.00", "Обувь для вас", "Rieker", "Женская обувь", "15", "Ботинки на молнии с декоративной пряжкой FRAU", None),
            ("N457T5", "Полуботинки", "шт.", "4600.00", "Kari", "CROSBY", "Женская обувь", "3", "Полуботинки Ботинки черные зимние, мех", None),
            ("D364R4", "Туфли", "шт.", "12400.00", "Kari", "Kari", "Женская обувь", "16", "Туфли Luiza Belly женские Kate-lazo черные из натуральной замши", None),
            ("S326R5", "Тапочки", "шт.", "9900.00", "Обувь для вас", "CROSBY", "Мужская обувь", "17", "Мужские кожаные тапочки \"Профиль С.Дали\"", None),
            ("L754R4", "Полуботинки", "шт.", "1700.00", "Kari", "Kari", "Женская обувь", "2", "Полуботинки kari женские WB2020SS-26, размер 38, цвет: черный", None),
            ("M542T5", "Кроссовки", "шт.", "2800.00", "Обувь для вас", "Rieker", "Мужская обувь", "18", "Кроссовки мужские TOFA", None),
            ("D268G5", "Туфли", "шт.", "4399.00", "Обувь для вас", "Rieker", "Женская обувь", "3", "Туфли Rieker женские демисезонные, размер 36, цвет коричневый", None),
            ("T324F5", "Сапоги", "шт.", "4699.00", "Kari", "CROSBY", "Женская обувь", "2", "Сапоги замша Цвет: синий", None),
            ("K358H6", "Тапочки", "шт.", "599.00", "Kari", "Rieker", "Мужская обувь", "20", "Тапочки мужские синие р.41", None),
            ("H535R5", "Ботинки", "шт.", "2300.00", "Обувь для вас", "Rieker", "Женская обувь", "2", "Женские Ботинки демисезонные", None),
        ]
        product_objects = {}
        for article, name, unit, price, supplier, manufacturer, category, discount, description, image in products:
            product, _ = Product.objects.update_or_create(
                article=article,
                defaults={
                    "name": name,
                    "unit": unit,
                    "price": Decimal(price),
                    "supplier": suppliers[supplier],
                    "manufacturer": manufacturers[manufacturer],
                    "category": categories[category],
                    "discount": Decimal(discount),
                    "description": description,
                    "image": image or "",
                },
            )
            product_objects[article] = product

        stocks = {
            "A112T4": 6,
            "F635R4": 13,
            "H782T5": 5,
            "G783F5": 8,
            "J384T6": 16,
            "D572U8": 6,
            "F572H7": 14,
            "D329H3": 4,
            "B320R5": 6,
            "G432E4": 15,
            "S213E3": 6,
            "E482R4": 14,
            "S634B5": 0,
            "K345R4": 3,
            "O754F4": 18,
            "G531F4": 9,
            "J542F5": 0,
            "B431R5": 5,
            "P764G4": 15,
            "C436G5": 9,
            "F427R5": 11,
            "N457T5": 13,
            "D364R4": 5,
            "S326R5": 15,
            "L754R4": 7,
            "M542T5": 3,
            "D268G5": 12,
            "T324F5": 5,
            "K358H6": 2,
            "H535R5": 7,
        }
        for article, quantity in stocks.items():
            ProductStock.objects.update_or_create(
                product=product_objects[article],
                size=default_size,
                defaults={"quantity": quantity},
            )

        orders = [
            (1, "1diph5e@tutanota.com", 0, "2025-02-27", "2025-04-20", "901", "Завершен"),
            (2, "94d5ous@gmail.com", 10, "2022-09-28", "2025-04-21", "902", "Завершен"),
            (3, "uth4iz@mail.com", 1, "2025-03-21", "2025-04-22", "903", "Завершен"),
            (4, "yzls62@outlook.com", 10, "2025-02-20", "2025-04-23", "904", "Завершен"),
            (5, "1diph5e@tutanota.com", 1, "2025-03-17", "2025-04-24", "905", "Завершен"),
            (6, "94d5ous@gmail.com", 14, "2025-03-01", "2025-04-25", "906", "Завершен"),
            (7, "uth4iz@mail.com", 2, "2025-02-28", "2025-04-26", "907", "Завершен"),
            (8, "yzls62@outlook.com", 18, "2025-03-31", "2025-04-27", "908", "Новый"),
            (9, "1diph5e@tutanota.com", 4, "2025-04-02", "2025-04-28", "909", "Новый"),
            (10, "1diph5e@tutanota.com", 18, "2025-04-03", "2025-04-29", "910", "Новый"),
        ]
        order_objects = {}
        for order_id, login, point_index, order_date, delivery_date, pickup_code, status in orders:
            order, _ = Order.objects.update_or_create(
                id=order_id,
                defaults={
                    "user": AppUser.objects.get(login=login),
                    "point": point_objects[point_index],
                    "order_date": order_date,
                    "delivery_date": delivery_date,
                    "pickup_code": pickup_code,
                    "status": status,
                },
            )
            order_objects[order_id] = order

        items = [
            (1, "A112T4", 2),
            (1, "F635R4", 2),
            (2, "H782T5", 1),
            (2, "G783F5", 1),
            (3, "J384T6", 10),
            (3, "D572U8", 10),
            (4, "F572H7", 5),
            (4, "D329H3", 4),
            (5, "A112T4", 2),
            (5, "F635R4", 2),
            (6, "H782T5", 1),
            (6, "G783F5", 1),
            (7, "J384T6", 10),
            (7, "D572U8", 10),
            (8, "F572H7", 5),
            (8, "D329H3", 4),
            (9, "B320R5", 5),
            (9, "G432E4", 1),
            (10, "S213E3", 5),
            (10, "E482R4", 5),
        ]
        for order_id, article, quantity in items:
            OrderItem.objects.update_or_create(
                order=order_objects[order_id],
                product=product_objects[article],
                size=default_size,
                defaults={"quantity": quantity},
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data loaded: "
                f"{AppUser.objects.count()} users, "
                f"{Product.objects.count()} products, "
                f"{Order.objects.count()} orders."
            )
        )
