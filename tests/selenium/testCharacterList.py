from django.contrib.auth.models import User
from apps.character.models import *
from django.test import LiveServerTestCase
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import time
from selenium.webdriver.firefox.options import Options
from django.core.management import call_command
from selenium.webdriver.support.ui import Select
from selenium.common.exceptions import NoSuchElementException

class TestCharacterList(StaticLiveServerTestCase):

    def login(self):
        self.browser.get(f'{self.live_server_url}/authorization/')  # шлях до сторінки логіну

        # Знайти поля та ввести дані
        self.browser.find_element(By.NAME, 'username').send_keys('testuser')
        self.browser.find_element(By.NAME, 'password').send_keys('password123')
        self.browser.find_element(By.CLASS_NAME, "button").click()

        time.sleep(1)  # почекай трохи, поки сторінка перезавантажиться

    def setUp(self):
        chrome_prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False
        }

        options = webdriver.ChromeOptions()
        options.add_experimental_option("prefs", chrome_prefs)

        self.browser = webdriver.Chrome(options=options)

        # Якщо користувач або інші об'єкти ще не створені — створюємо їх
        self.user= User.objects.create(username='testuser')
        self.user.set_password('password123')
        self.user.save()

        al = Alignment.objects.all()
        alt = Alignment.objects.all().exists()

        if not Alignment.objects.all().exists():
            call_command('loaddata', 'load_alignment')
            call_command('loaddata', 'load_characteristics')
            call_command('loaddata', 'load_cubes')
            call_command('loaddata', 'load_skill')

        self.race= Race.objects.create(name="Людина")
        self.race.save()
        self.char_class = CharacterClass.objects.create(name="Воїн")
        self.race.save()
        self.damage_type = DamageType.objects.create(name="Рублячий")
        self.damage_type.save()

        self.character = Character.objects.create(
            name="TestCharacter",
            user=self.user,
            race=self.race,
            characterClass=self.char_class
        )
        self.character.save()

        self.login()

    def tearDown(self):
        # InventoryItem.objects.all().delete()
        # Ability.objects.all().delete()
        # CustomAbility.objects.all().delete()
        # Weapon.objects.all().delete()
        # Character.objects.all().delete()
        # User.objects.all().delete()
        self.browser.quit()
    
    def openCharacter(self):
        b = self.browser

        self.browser.get(f'{self.live_server_url}/character/{self.character.id}/')

    def testLogin(self):
        self.assertIn("Homepage", self.browser.title)
    
    def testCreateCharacterSheet(self):
        b = self.browser

        b.find_element(By.ID, "characterList").click()
        b.find_element(By.CLASS_NAME, "add-character").click()

        b.find_element(By.ID, "id_name").send_keys("Тестовий персонаж")


        Select(b.find_element(By.ID, "id_race")).select_by_visible_text("Людина")
        Select(b.find_element(By.ID, "id_character_class")).select_by_visible_text("Воїн")

        b.find_element(By.ID, "id_strengthValue").send_keys("12")
        b.find_element(By.ID, "id_dexterityValue").send_keys("14")
        b.find_element(By.ID, "id_constitutionValue").send_keys("13")
        b.find_element(By.ID, "id_intelligenceValue").send_keys("10")
        b.find_element(By.ID, "id_wisdomValue").send_keys("11")
        b.find_element(By.ID, "id_charismaValue").send_keys("15")

        b.find_element(By.ID, "submitCharacter").click()

        self.assertIn("Тестовий персон", b.title)
    
    def testAddWeapon(self):
        damage_type = DamageType.objects.create(name="Рублячий")
        damage_type.save()
        self.openCharacter()

        b = self.browser

        b.find_element(By.ID, "add-weapon").click()

        time.sleep(1)
        weapon = b.find_element(By.CLASS_NAME, "weapon")
        name = weapon.find_element(By.ID, "name")
        

        self.assertIn("Новий предмет", name.get_attribute("value"))

        b.refresh()

        weapon = b.find_element(By.CLASS_NAME, "weapon")
        name = weapon.find_element(By.ID, "name")

        self.assertIn("Новий предмет", name.get_attribute("value"))

    
    def testDeleteWeapon(self):
        weapon = Weapon.objects.create(character=self.character, damage_type = self.damage_type)
        weapon.save()
        self.openCharacter()
        b = self.browser
        weapon = b.find_element(By.CLASS_NAME, "weapon")
        weapon.find_element(By.CLASS_NAME, "delete-button").click()

        self.assertTrue(Weapon.objects.filter(character=self.character).exists(), False)
    
    def testAddAbility(self):
        self.openCharacter()

        b = self.browser

        b.find_element(By.ID, "add-ability").click()

        time.sleep(1)
        ability = b.find_element(By.CLASS_NAME, "ability")
        name = ability.find_element(By.ID, "name")

        self.assertIn("Нова здібність", name.get_attribute("value"))

        b.refresh()

        ability = b.find_element(By.CLASS_NAME, "ability")
        name = ability.find_element(By.ID, "name")

        self.assertIn("Нова здібність", name.get_attribute("value"))   

    def testDeleteAbility(self):
        ability = CustomAbility.objects.create(character=self.character)
        ability.save()
        self.openCharacter()
        b = self.browser
        ability = b.find_element(By.CLASS_NAME, "ability")
        ability.find_element(By.CLASS_NAME, "delete-button").click()

        self.assertTrue(CustomAbility.objects.filter(character=self.character).exists(), False)
        
