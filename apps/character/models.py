from django.db import models
from django.dispatch import receiver
from django.db.models.signals import post_save

# Characteristics of a character
class Characteristic(models.Model):
    name = models.CharField(max_length=100, verbose_name='Characteristic Name')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Characteristic"
        verbose_name_plural = "Characteristics"

# Characteristic skill
class Skill(models.Model):
    name = models.CharField(max_length=100, verbose_name='Skill Name')
    characteristic = models.ForeignKey(Characteristic, on_delete=models.CASCADE, related_name='skills', verbose_name='Related Characteristic')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Skill"
        verbose_name_plural = "Skills"

# Character Ability Base class for Racial, Class and Subclass abilities
class Ability(models.Model):
    name = models.CharField(max_length=100, default="Нова здібність", verbose_name='Ability Name')
    active = models.BooleanField(default=False, verbose_name='Type of Ability')
    description = models.TextField(blank=True, default="", verbose_name='Ability Description')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Ability"
        verbose_name_plural = "Abilities"

class Alignment(models.Model):
    name = models.CharField(max_length=100, verbose_name='Alignment Name')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Alignment"
        verbose_name_plural = "Alignments"

# Character Class
class CharacterClass(models.Model):
    name = models.CharField(max_length=100, verbose_name='Class Name')
    castingCharacteristic = models.ForeignKey(Characteristic, blank=True, null=True, on_delete=models.SET_NULL, related_name='class_casting_characteristics', verbose_name='Casting Characteristic')
    spellcasting = models.BooleanField(default=False,  verbose_name='Spellcasting Availability')
    skills = models.ManyToManyField(Skill, blank=True, related_name='character_classes', verbose_name='Proficient Skills')
    abilities = models.ManyToManyField(Ability, blank=True, related_name='character_classes', verbose_name='Abilities')
    
    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Character Class"
        verbose_name_plural = "Character Classes"

# Characteristic Bonus from race 
class CharacteristicBonus(models.Model):
    characteristic = models.ForeignKey(Characteristic, null=True, on_delete=models.SET_NULL, related_name='bonuses', verbose_name='Related Characteristic')
    bonus = models.IntegerField(blank=True, verbose_name='Bonus Value')

    class Meta:
        verbose_name = "Characteristic Bonus"
        verbose_name_plural = "Characteristic Bonuses"

# Character Race
class Race(models.Model):
    name = models.CharField(max_length=100, verbose_name="Race Name")
    speed = models.IntegerField(default=30, verbose_name="Movement Speed")
    abilities = models.ManyToManyField(Ability, blank=True, related_name='races', verbose_name='Abilities') 
    characteristicBonuses = models.ManyToManyField(CharacteristicBonus, blank=True, related_name='races', verbose_name='Characteristic Bonuses')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Race"
        verbose_name_plural = "Races"

class Action(models.Model):
    name = models.CharField(max_length=100, verbose_name='Action Name')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Action"
        verbose_name_plural = "Actions"

class Cube(models.Model):
    name = models.CharField(max_length=100, verbose_name='Cube Name')
    sides = models.IntegerField(default=6, verbose_name='Number of Sides')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Cube"
        verbose_name_plural = "Cubes"

class DamageType(models.Model):
    name = models.CharField(max_length=100, verbose_name='Damage Type Name')
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Damage Type"
        verbose_name_plural = "Damage Types"

class Spell(models.Model):
    name = models.CharField(max_length=100, verbose_name='Spell Name')
    spellLevel = models.IntegerField(default=0, verbose_name='Spell Level')
    castingTime = models.CharField(max_length=100, verbose_name='Casting Time')
    range = models.CharField(max_length=100, verbose_name='Range')
    duration = models.CharField(max_length=100, verbose_name='Duration')
    components = models.CharField(max_length=100, verbose_name='Components')
    action = models.ForeignKey(Action, null=True, on_delete=models.SET_NULL, related_name='spells', verbose_name='Action Type')
    description = models.TextField(verbose_name='Spell Description')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Spell"
        verbose_name_plural = "Spells"

# Character
class Character(models.Model):
    user = models.ForeignKey('auth.User', null=True, on_delete=models.CASCADE, related_name='characters', verbose_name='User')
    name = models.CharField(max_length=100, default="new character", verbose_name='Character Name')
    lvl = models.IntegerField(default=1, verbose_name='Character Level')
    experience = models.IntegerField(default=0, verbose_name='Experience Points')
    race = models.ForeignKey(Race, null=True, on_delete=models.SET_NULL, related_name='characters', verbose_name='Race')
    characterClass = models.ForeignKey(CharacterClass, null=True, on_delete=models.SET_NULL, related_name='characters', verbose_name='Class')
    armorClass = models.IntegerField(default=10, verbose_name='Armor Class')
    additionalSpeed = models.IntegerField(default=0, verbose_name='Additional Speed')
    maxHitPoints = models.IntegerField(default=0, verbose_name='Maximum Hit Points')
    currentHitPoints = models.IntegerField(default=0, verbose_name='Current Hit Points')
    temporaryHitPoints = models.IntegerField(default=0, verbose_name='Temporary Hit Points')
    spells = models.ManyToManyField(Spell, blank=True, related_name='characters', verbose_name='Known Spells')

    def getSpeed(self):
        return self.race.speed+self.additionalSpeed
    

    class Meta:
        verbose_name = "Character"
        verbose_name_plural = "Characters"

class CustomAbility(Ability):
    character = models.ForeignKey(Character, on_delete=models.CASCADE, verbose_name="Related character", related_name="custom_abilities")

    class Meta:
        verbose_name = "Custom Ability"
        verbose_name_plural = "Custom Abilities"
    
    def __str__(self):
        return f"{self.name} ({self.character.name})"

class InventoryItem(models.Model):
    character = models.ForeignKey(Character, on_delete=models.CASCADE, verbose_name="Related character", related_name="items")
    name = models.CharField(default="Новий предмет", max_length=100, verbose_name='Item Name')
    weight = models.IntegerField(default=0, verbose_name='Item Weight') 
    quantity = models.IntegerField(default=1, verbose_name='Item Quantity')

    def __str__(self):
        return f"{self.name} ({self.quantity})"

    class Meta:
        verbose_name = "Inventory Item"
        verbose_name_plural = "Inventory Items"
    
class Weapon(InventoryItem):
    characteristic = models.ForeignKey(Characteristic, default=1, null=True, on_delete=models.SET_NULL, related_name='weapons', verbose_name='Weapon Characteristic')
    damage = models.ForeignKey(Cube, default=3, null=True, on_delete=models.SET_NULL, related_name='weapons', verbose_name='Weapon Damage')
    amount = models.IntegerField(default=1, verbose_name='Weapon Amount')
    damage_type = models.ForeignKey(DamageType, default=1, null=True, on_delete=models.SET_NULL, related_name='weapons', verbose_name='Weapon Damage Type')


class Purse(models.Model):
    character = models.OneToOneField(Character, on_delete=models.CASCADE, verbose_name="Related character", related_name="purse")
    copper = models.IntegerField(default=0, verbose_name='Copper Coins')
    silver = models.IntegerField(default=0, verbose_name='Silver Coins')
    gold = models.IntegerField(default=0, verbose_name='Gold Coins')
    electrum = models.IntegerField(default=0, verbose_name='Electrum Coins')
    platinum = models.IntegerField(default=0, verbose_name='Platinum Coins')

    class Meta:
        verbose_name = "Purse"
        verbose_name_plural = "Purses"
    
# Player Characteristic
class CharacterCharacteristics(models.Model):
    character = models.OneToOneField(Character, on_delete=models.CASCADE, verbose_name="Related character", related_name="characteristics")
    strengthValue = models.IntegerField(default=10, verbose_name='Strength Value')
    dexterityValue = models.IntegerField(default=10, verbose_name='Dexterity Value')
    constitutionValue = models.IntegerField(default=10, verbose_name='Constitution Value')
    intelligenceValue = models.IntegerField(default=10, verbose_name='Intelligence Value')
    wisdomValue = models.IntegerField(default=10, verbose_name='Wisdom Value')
    charismaValue = models.IntegerField(default=10, verbose_name='Charisma Value')
    savethrows = models.ManyToManyField(Characteristic, blank=True, verbose_name='Save Throws')

    class Meta:
        verbose_name = "Character Characteristic"
        verbose_name_plural = "Character Characteristics"

class Personalisation(models.Model):
    character = models.OneToOneField(Character, on_delete=models.CASCADE, verbose_name="Related character", related_name="Personalization")
    background = models.TextField(default="Nobody",  blank=True, verbose_name='Background')
    height = models.IntegerField(default=0, blank=True, verbose_name='Height')
    weight = models.IntegerField(default=0, blank=True, verbose_name='Weight')
    age = models.IntegerField(default=0, blank=True, verbose_name='Age')
    skinColor = models.CharField(default="", blank=True, max_length=100, verbose_name='Skin Color')
    hair = models.CharField(default="", blank=True, max_length=100, verbose_name='Hair')
    eyes = models.CharField(default="", blank=True, max_length=100, verbose_name='Eyes')
    alignment = models.ForeignKey(Alignment, blank=True, null=True, on_delete=models.SET_NULL, related_name='personalisation', verbose_name='Alignment')
    ideals = models.TextField(default="", blank=True, verbose_name='Ideals')
    appearance = models.TextField(default="", blank=True, verbose_name='Appearance')
    origin = models.TextField(default="", blank=True, verbose_name='Origin')
    traits = models.TextField(default="", blank=True, verbose_name='Traits')
    affections = models.TextField(default="", blank=True, verbose_name='Affections')
    weaknesses = models.TextField(default="", blank=True, verbose_name='Weaknesses')

    class Meta:
        verbose_name = "Personalisation"
        verbose_name_plural = "Personalisations"

class Notes(models.Model):
    character = models.ForeignKey(Character, on_delete=models.CASCADE, verbose_name="Related character", related_name="notes")
    title = models.CharField(max_length=100, blank=True, default="Нова записка", verbose_name='Note Title')
    text = models.TextField(blank=True, verbose_name='Note Content')
   
    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"

    # Character Spellslots 
class SpellSlot(models.Model):
    character = models.ForeignKey(Character, on_delete=models.CASCADE, verbose_name="Related character", related_name="spellslots")
    spellLevel = models.IntegerField(default=0, verbose_name='Spell Level')
    maxNumberOfSlots = models.IntegerField(default=0, verbose_name='Maximum Number of Slots')
    currentSlots = models.IntegerField(default=0, verbose_name='Current Number of Slots')
    
    class Meta:
        verbose_name = "Spell Slot"
        verbose_name_plural = "Spell Slots"

# Сигнал після створення персонажа
@receiver(post_save, sender=Character)
def initialData(sender, instance, created, **kwargs):
    if created:
        for level in range(0, 10):  # рівні 0-9
            SpellSlot.objects.get_or_create(character=instance, spellLevel=level)
        
        
        CharacterCharacteristics.objects.get_or_create(character=instance)
        Personalisation.objects.get_or_create(character=instance)
        Purse.objects.get_or_create(character=instance)
