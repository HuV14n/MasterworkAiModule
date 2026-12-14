import json
from django.forms.models import model_to_dict
from apps.character.models import (
    Character, Weapon, SpellSlot, CharacterCharacteristics,
    CustomAbility, InventoryItem, Personalisation, Purse, Notes
)

def export_character(character: Character) -> str:
    data = {}

    # Основна інформація про персонажа (без spells)
    character_data = model_to_dict(character, exclude=["spells"])
    character_data["race"] = character.race.name if character.race else None
    character_data["characterClass"] = character.characterClass.name if character.characterClass else None
    data["character"] = character_data

    # Spells
    data["spells"] = [
        {
            **model_to_dict(spell),
            "action": spell.action.name if spell.action else None
        }
        for spell in character.spells.all()
    ]

    # Custom Abilities
    data["custom_abilities"] = [
        model_to_dict(ability)
        for ability in character.custom_abilities.all()
    ]

    # Inventory Items (без зброї)
    data["items"] = [
        model_to_dict(item)
        for item in character.items.exclude(id__in=Weapon.objects.filter(character=character).values_list("id", flat=True))
    ]

    # Weapons
    data["weapons"] = [
        {
            **model_to_dict(weapon),
            "characteristic": weapon.characteristic.name if weapon.characteristic else None,
            "damage": weapon.damage.name if weapon.damage else None,
            "damage_type": weapon.damage_type.name if weapon.damage_type else None,
        }
        for weapon in Weapon.objects.filter(character=character)
    ]

    # Purse
    if hasattr(character, 'purse'):
        data["purse"] = model_to_dict(character.purse)

    # Characteristics
    if hasattr(character, 'characteristics'):
        stats = model_to_dict(character.characteristics)
        stats["savethrows"] = list(character.characteristics.savethrows.values_list('name', flat=True))
        data["characteristics"] = stats

    # Personalisation
    if hasattr(character, 'Personalization'):
        personal = model_to_dict(character.Personalization)
        personal["alignment"] = character.Personalization.alignment.name if character.Personalization.alignment else None
        data["personalisation"] = personal

    # Notes
    data["notes"] = [
        model_to_dict(note)
        for note in character.notes.all()
    ]

    # Spell Slots
    data["spellslots"] = [
        model_to_dict(slot)
        for slot in character.spellslots.all()
    ]

    return json.dumps(data, indent=4, ensure_ascii=False)

