from django.shortcuts import render, get_object_or_404, redirect
from apps.character.models import *
from math import floor
from itertools import chain
from apps.character.forms import CharacterCreationForm
import json
from django.http import JsonResponse
from django.http import HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from apps.character.utils.export_character import *
from apps.character.utils.import_character import *

# Відображення списку персонажів користувача
@login_required(login_url="/login/")
def characters_view(request):
    user = request.user
    characters = Character.objects.filter(user=user)
    creationForm = CharacterCreationForm()

    return render(request, 'character/characters.html', {
        'user': user,
        'characters': characters,
        'createCharacterForm': creationForm,
    })

@login_required(login_url="/login/")
def create_character_view(request):
    if request.method == "POST":
        var = request.POST

        race = Race.objects.get(id=var.get("race"))
        character_class = CharacterClass.objects.get(id=var.get("character_class"))

        new_character = Character.objects.create(
            user=request.user,
            name=var.get("name"), 
            race=race, 
            characterClass=character_class, 
        )
        
        characteristics=CharacterCharacteristics.objects.get(character = new_character)

        characteristics.strengthValue = int(var.get("strengthValue"))
        characteristics.dexterityValue = int(var.get("dexterityValue"))
        characteristics.constitutionValue = int(var.get("constitutionValue"))
        characteristics.intelligenceValue = int(var.get("intelligenceValue"))
        characteristics.wisdomValue = int(var.get("wisdomValue"))
        characteristics.charismaValue = int(var.get("charismaValue"))
        
        characteristics.save()
    
        return redirect(character_view, new_character.id)

@login_required(login_url="/login/")
def export_character_view(request, character_id):
    character = Character.objects.get(id=character_id, user=request.user)

    json_data = export_character(character)

    response = HttpResponse(json_data, content_type='application/json')
    response['Content-Disposition'] = f'attachment; filename=character_{character.id}.json'
    return response

@login_required
def import_character_view(request):
    if request.method == 'POST' and request.FILES.get('json_file'):
        file = request.FILES['json_file']
        try:
            data = file.read().decode('utf-8')
            character = import_character(data, user=request.user)
            messages.success(request, f"Персонажа «{character.name}» успішно імпортовано.")
            return redirect(character_view, character.id)
        except Exception as e:
            messages.error(request, f"Помилка при імпорті: {str(e)}")

    return redirect(character_view, character.id)

@login_required(login_url="/login/")
def delete_character_view(request, character_id):
    method = request.method

    if method == "POST":

        character = Character.objects.get(id=character_id)
        character.delete()

    return redirect(characters_view)

@login_required(login_url="/login/")
def save_characteristic(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        characteristic = data.get('name')
        value = data.get('value')

        try:
            char_obj = CharacterCharacteristics.objects.get(character=character)
            match characteristic:
                case "Strength":
                    char_obj.strengthValue = value
                case "Dexterity":
                    char_obj.dexterityValue = value
                case "Constitution":
                    char_obj.constitutionValue = value
                case "Intelligence":
                    char_obj.intelligenceValue = value
                case "Wisdom":
                    char_obj.wisdomValue = value
                case "Charisma":
                    char_obj.charismaValue = value
            
            char_obj.save()
            return JsonResponse({'success': True})
        except:
            return JsonResponse({'success': False, 'error': 'Object not found'})

@login_required(login_url="/login/")
def save_statblock(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        block = data.get('name')
        value = data.get('value')

        try:
            match block:
                case "armor":
                    character.armorClass = value
                case "speed":
                    character.additionalSpeed = int(value)-character.race.speed
                case "currentHitPoints":
                    character.currentHitPoints = value
                case "maxHitPoints":
                    character.maxHitPoints = value
            
            character.save()
            return JsonResponse({'success': True})
        except:
            return JsonResponse({'success': False, 'error': 'Object not found'})

@login_required(login_url="/login/")
def save_character_info(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        block = data.get('name')
        value = data.get('value')

        try:
            match block:
                case "name":
                    character.name = value
                case "class":
                    character.characterClass = CharacterClass.objects.get(id=value)
                case "race":
                    character.race = Race.objects.get(id=value)
                case "level":
                    character.lvl = value
                case _:
                    return JsonResponse({'success': False, 'error': 'Field not found'})
            character.save()
            if(block == "race" or block == "class"):
                return JsonResponse({'success': True, 'reload': True})
            
            return JsonResponse({'success': True})
            
        except:
            return JsonResponse({'success': False, 'error': 'Object not found'})

@login_required(login_url="/login/")      
def save_note(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        note = Notes.objects.get(character=character, id=data.get("id"))
        name = data.get('name')
        value = data.get('value')

        try:
            match name:
                case "title":
                    note.title = value
                case "text":
                    note.text = value
                case _:
                    return JsonResponse({'success': False, 'error': 'Field not found'})
            note.save()
            
            return JsonResponse({'success': True})
            
        except:
            return JsonResponse({'success': False, 'error': 'Object not found'})

@login_required(login_url="/login/")
def add_weapon(request, character_id):
    if(request.method == 'POST'):
        character = Character.objects.get(id=character_id)
        try:
            weapon = Weapon.objects.create(
                character=character,
                damage_type=DamageType.objects.first(),  # або створити явно
                damage=Cube.objects.first(),
                characteristic=Characteristic.objects.first()
            )
            weapon.save()
            return JsonResponse({'success': True, 'name': weapon.name, 'char': weapon.characteristic.name, 'dice': str(weapon.amount)+weapon.damage.name, 'damage': weapon.damage_type.name})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

@login_required(login_url="/login/")
def add_ability(request, character_id):
    if(request.method == 'POST'):
        character = Character.objects.get(id=character_id)
        try:
            ability = CustomAbility.objects.create(
                character=character
            )
            
            ability.save()
            return JsonResponse({'success': True, 'id': ability.id, 'name': ability.name, 'desc': ability.description})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

@login_required(login_url="/login/")
def add_item(request, character_id):
    if(request.method == 'POST'):
        character = Character.objects.get(id=character_id)
        try:
            item = InventoryItem.objects.create(
                character=character
            )
            
            item.save()
            return JsonResponse({'success': True, 'id': item.id, 'name': item.name, 'desc': item.quantity})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

@login_required(login_url="/login/") 
def add_note(request, character_id):
    if(request.method == 'POST'):
        character = Character.objects.get(id=character_id)
        try:
            note = Notes.objects.create(
                character=character
            )
            
            note.save()
            return JsonResponse({'success': True, 'id': note.id, 'title': note.title, 'text': note.text})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

@login_required(login_url="/login/")
def save_abilities_field(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        id=data.get('id')
        name = data.get('name')
        value = data.get('value')
        section = data.get('section')

        if section == "ability":
            try:
                ability = CustomAbility.objects.get(id=id, character=character)
                match name:
                    case "name":
                        ability.name = value
                    case "description":
                        ability.description = value
                    case _:
                        return JsonResponse({'success': False, 'error': 'Field not found'})
                ability.save()
                return JsonResponse({'success': True})
            except CustomAbility.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Ability not found'})
        elif section == "weapon":
            try:
                weapon = Weapon.objects.get(id=id, character=character)
                match name:
                    case "name":
                        weapon.name = value
                    case "char":
                        weapon.characteristic = Characteristic.objects.get(id=value)
                    case "dmg":
                        amount, cube = value.split("к")
                        weapon.damage = Cube.objects.get(name="к"+cube)
                        weapon.amount = int(amount)
                    case "dmgt":
                        weapon.damage_type = DamageType.objects.get(id=value)
                    case _:
                        return JsonResponse({'success': False, 'error': 'Field not found'})
                weapon.save()
                return JsonResponse({'success': True})
            except Weapon.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Weapon not found'})
        return JsonResponse({'success': False, 'error': 'Object not found'})    

@login_required(login_url="/login/")
def save_inventory_item(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        id = data.get('id')
        name = data.get('name')
        value = data.get('value')

        try:
            item = InventoryItem.objects.get(id=id, character=character)
            name, amount = map(str.strip, value.split("-"))
            item.name = name
            item.quantity = ''.join(filter(str.isdigit, amount))
            item.save()
            return JsonResponse({'success': True})
        except InventoryItem.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item not found'})

@login_required(login_url="/login/")
def save_inventory_purse(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        name = data.get('name')
        value = data.get('value')

        try:
            purse = Purse.objects.get(character=character)
            
            match name:
                case "copper":
                    purse.copper = int(value)
                case "silver":
                    purse.silver = int(value)
                case "electrum":
                    purse.electrum = int(value)
                case "gold":
                    purse.gold = int(value)
                case "platinum":
                    purse.platinum = int(value)
                case _:
                    return JsonResponse({'success': False, 'error': 'Item not found'})
            purse.save()
            return JsonResponse({'success': True})
        except Purse.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Purse not found'})

@login_required(login_url="/login/")
def save_personalization(request, character_id):
    if(request.method == 'POST'):
        data = json.loads(request.body)
        character = Character.objects.get(id=character_id)
        name = data.get('name')
        value = data.get('value')
        section = data.get('section')
        try:
            persObj = Personalisation.objects.get(character=character)
                
            match section:
                case "text":
                    match name:
                        case "background":
                            persObj.background = value
                        case "alignment":
                            persObj.alignment = Alignment.objects.get(id=value);
                        case "height":
                            persObj.height = int(value);
                        case "weight":
                            persObj.weight = int(value);
                        case "age":
                            persObj.age = int(value);
                        case "eyes":
                            persObj.eyes = value;
                        case "hair":
                            persObj.hair = value;
                        case "skinColor":
                            persObj.skinColor = value;
                        case _:
                            return JsonResponse({'success': False, 'error': 'Field not found'})   
                case "areatext":
                    match name:
                        case "appearance":
                            persObj.appearance = value
                        case "origin":
                            persObj.origin = value
                        case "traits":
                            persObj.traits = value
                        case "ideals":
                            persObj.ideals = value
                        case "affections":
                            persObj.affections = value
                        case "weaknesses":
                            persObj.weaknesses = value
                        case _:
                            return JsonResponse({'success': False, 'error': 'Field not found'})   
                case _:
                    return JsonResponse({'success': False, 'error': 'Section not found'})
            persObj.save()
            return JsonResponse({'success': True})
        except persObj.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Object not found'})

@login_required(login_url="/login/")
def delete_object(request, character_id, name):
    if(request.method == 'DELETE'):
        character = Character.objects.get(id=character_id)
        try:
            data = json.loads(request.body)
            match name:
                case "weapon":
                    weapon = Weapon.objects.get(id=data.get('id'))
                    weapon.delete()
                case "ability":
                    ability = Ability.objects.get(id=data.get('id'))
                    ability.delete()
                case "item":
                    item = InventoryItem.objects.get(id=data.get('id'))
                    item.delete()
                case "note":
                    note = Notes.objects.get(id=data.get('id'))
                    note.delete()
                case _:
                    return JsonResponse({'success': False, 'error': "Unknown object type"})
                
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': "Unknown object type"})

@login_required(login_url="/login/")
# Відображення одного персонажа
def character_view(request, character_id):
    user = request.user
    character = get_object_or_404(Character, id=character_id)

    proficiency_bonus = calculate_proficiency_bonus(character.lvl)
    full_characteristics = get_full_characteristics(character, proficiency_bonus)
    abilities = list(chain(character.characterClass.abilities.all(), character.race.abilities.all(), character.custom_abilities.all()))
    items = InventoryItem.objects.filter(character=character)
    weapons = Weapon.objects.filter(character=character)
    spells_by_level = get_spells_by_level(character)
    personalisation = Personalisation.objects.get(character=character)
    notes = Notes.objects.filter(character=character)
    purse = Purse.objects.get(character=character)

    races = Race.objects.all()
    classes=CharacterClass.objects.all()
    cubes = Cube.objects.all()
    damage_types = DamageType.objects.all()
    chars = Characteristic.objects.all()
    alignments = Alignment.objects.all()

    context = {
        'user': user,
        'character': character,
        'proficiency_bonus': proficiency_bonus,
        'full_characteristics': full_characteristics,
        'abilities': abilities,
        'items': items,
        'weapons': weapons,
        'spells_by_level': spells_by_level,
        'notes': notes,
        'personalisation': personalisation,
        'purse': purse,
        'races': races,
        'classes': classes,
        'cubes': cubes,
        'damage_types': damage_types,
        'chars': chars,
        'alignments': alignments
    }

    return render(request, 'character/character.html', context)
    
# Обчислення бонусу майстерності
def calculate_proficiency_bonus(level):
    return 2 + floor((level - 0.1) / 4)

# Формування повної інформації про характеристики і навички
def get_full_characteristics(character, proficiency_bonus):
    char_char = CharacterCharacteristics.objects.get(character=character)
    characteristics = Characteristic.objects.all()
    
    characteristic_field_map = {
        'Strength': 'strengthValue',
        'Dexterity': 'dexterityValue',
        'Constitution': 'constitutionValue',
        'Intelligence': 'intelligenceValue',
        'Wisdom': 'wisdomValue',
        'Charisma': 'charismaValue',
    }

    full_characteristics = []

    for characteristic in characteristics:
        char_value = getattr(char_char, characteristic_field_map.get(characteristic.name, ''), 10)
        skills_data = []

        for skill in Skill.objects.filter(characteristic=characteristic):
            is_proficient = skill in character.characterClass.skills.all()
            skill_value = floor((char_value - 10) / 2) + (proficiency_bonus if is_proficient else 0)
            skills_data.append({'skill': skill, 'value': skill_value})

        full_characteristics.append({
            'characteristic': characteristic,
            'value': char_value,
            'skills': skills_data,
        })

    return full_characteristics

# Групування заклять за рівнями
def get_spells_by_level(character):
    spells_by_level = []
    for slot in SpellSlot.objects.filter(character=character):
        spells = character.spells.filter(spellLevel=slot.spellLevel)
        spells_by_level.append({
            'lvl': slot.spellLevel,
            'spells': spells,
        })
    return spells_by_level