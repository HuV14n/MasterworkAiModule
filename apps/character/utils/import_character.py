import json
from django.contrib.auth.models import User
from apps.character.models import *
from django.db.models.signals import post_save

def import_character(json_data: str, user: User) -> Character:
    data = json.loads(json_data)
    
    post_save.disconnect(initialData, sender=Character)

    # Отримуємо race і class
    race = Race.objects.filter(name=data["character"]["race"]).first()
    char_class = CharacterClass.objects.filter(name=data["character"]["characterClass"]).first()

    # Створення персонажа
    character = Character.objects.create(
        user=user,
        name=data["character"]["name"],
        lvl=data["character"]["lvl"],
        experience=data["character"]["experience"],
        race=race,
        characterClass=char_class,
        armorClass=data["character"]["armorClass"],
        additionalSpeed=data["character"]["additionalSpeed"],
        maxHitPoints=data["character"]["maxHitPoints"],
        currentHitPoints=data["character"]["currentHitPoints"],
        temporaryHitPoints=data["character"]["temporaryHitPoints"],
    )

    
    # Custom Abilities
    for ability_data in data.get("custom_abilities", []):
        CustomAbility.objects.get_or_create(
            character=character,
            name=ability_data["name"],
            active=ability_data["active"],
            description=ability_data["description"]
        )

    # Інвентар без зброї
    weapon_ids = {w["id"] for w in data.get("weapons", [])}
    for item_data in data.get("items", []):
        if item_data["id"] not in weapon_ids:
            InventoryItem.objects.get_or_create(
                character=character,
                name=item_data["name"],
                weight=item_data["weight"],
                quantity=item_data["quantity"]
            )

    # Зброя
    for weapon_data in data.get("weapons", []):
        Weapon.objects.get_or_create(
            character=character,
            name=weapon_data["name"],
            weight=weapon_data["weight"],
            quantity=weapon_data["quantity"],
            amount=weapon_data["amount"],
            characteristic=Characteristic.objects.filter(name=weapon_data["characteristic"]).first(),
            damage_type=Characteristic.objects.filter(name=weapon_data["damage_type"]).first(),
            damage=None  # Можна також додати фільтрацію за назвою damage
        )

    # Гаманець
    if "purse" in data:
        Purse.objects.get_or_create(
            character=character,
            copper=data["purse"]["copper"],
            silver=data["purse"]["silver"],
            gold=data["purse"]["gold"],
            electrum=data["purse"]["electrum"],
            platinum=data["purse"]["platinum"],
        )

    # Характеристики
    if "characteristics" in data:
        stats = data["characteristics"]
        characteristics, _ = CharacterCharacteristics.objects.get_or_create(character=character)
        characteristics.strengthValue = stats["strengthValue"]
        characteristics.dexterityValue = stats["dexterityValue"]
        characteristics.constitutionValue = stats["constitutionValue"]
        characteristics.intelligenceValue = stats["intelligenceValue"]
        characteristics.wisdomValue = stats["wisdomValue"]
        characteristics.charismaValue = stats["charismaValue"]
        characteristics.save()

        for name in stats.get("savethrows", []):
            char = Characteristic.objects.filter(name=name).first()
            if char:
                characteristics.savethrows.add(char)

    # Персоналізація
    if "personalisation" in data:
        pers = data["personalisation"]
        alignment = Alignment.objects.filter(name=pers["alignment"]).first() if pers["alignment"] else None
        personalization, _ = Personalisation.objects.get_or_create(character=character)
        personalization.background = pers["background"]
        personalization.height = pers["height"]
        personalization.weight = pers["weight"]
        personalization.age = pers["age"]
        personalization.skinColor = pers["skinColor"]
        personalization.hair = pers["hair"]
        personalization.eyes = pers["eyes"]
        personalization.alignment = alignment
        personalization.ideals = pers["ideals"]
        personalization.appearance = pers["appearance"]
        personalization.origin = pers["origin"]
        personalization.traits = pers["traits"]
        personalization.affections = pers["affections"]
        personalization.weaknesses = pers["weaknesses"]
        personalization.save()

    # Нотатки
    for note_data in data.get("notes", []):
        Notes.objects.get_or_create(
            character=character,
            title=note_data["title"],
            text=note_data["text"]
        )

    # Spell slots
    for level in range(0, 10):  # рівні 0-9
            SpellSlot.objects.get_or_create(character=character, spellLevel=level)

        # Додавання заклять
    for spell_data in data.get("spells", []):
        spell = Spell.objects.filter(name=spell_data["name"]).first()
        if spell:
            character.spells.add(spell)

    
    post_save.connect(initialData, sender=Character)

    return character
