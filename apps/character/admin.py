from django.contrib import admin
from .models import *

# Inline для InventoryItem (базового)
class InventoryItemInline(admin.TabularInline):
    model = InventoryItem
    extra = 1

# Inline для Weapon (успадкований від InventoryItem)
class WeaponInline(admin.TabularInline):
    model = Weapon
    extra = 1
    verbose_name_plural = "Weapons"

# Inline для Purses
class PurseInline(admin.StackedInline):
    model = Purse
    can_delete = False

# Inline для CharacterCharacteristics
class CharacterCharacteristicsInline(admin.StackedInline):
    model = CharacterCharacteristics
    can_delete = False

# Inline для Personalisation
class PersonalisationInline(admin.StackedInline):
    model = Personalisation
    can_delete = False

# Inline для Notes
class NotesInline(admin.StackedInline):
    model = Notes
    extra = 1

# Inline для SpellSlot
class SpellSlotInline(admin.TabularInline):
    model = SpellSlot
    extra = 1

# --- Admins ---

@admin.register(Characteristic)
class CharacteristicAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'characteristic')
    list_filter = ('characteristic',)
    search_fields = ('name',)


@admin.register(CharacterCharacteristics)
class CharacterCharacteristicsAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'strengthValue', 'dexterityValue', 'constitutionValue',
        'intelligenceValue', 'wisdomValue', 'charismaValue',
    )
    filter_horizontal = ('savethrows',)


@admin.register(Ability)
class AbilityAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'active')
    list_filter = ('active',)
    search_fields = ('name', 'description')


@admin.register(CharacterClass)
class CharacterClassAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'spellcasting', 'castingCharacteristic')
    list_filter = ('spellcasting',)
    search_fields = ('name',)
    filter_horizontal = ('skills', 'abilities')


@admin.register(CharacteristicBonus)
class CharacteristicBonusAdmin(admin.ModelAdmin):
    list_display = ('id', 'characteristic', 'bonus')


@admin.register(Race)
class RaceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'speed')
    filter_horizontal = ('abilities', 'characteristicBonuses')
    search_fields = ('name',)


@admin.register(Action)
class ActionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(SpellSlot)
class SpellSlotAdmin(admin.ModelAdmin):
    list_display = ('id', 'character', 'spellLevel', 'maxNumberOfSlots', 'currentSlots')


@admin.register(Spell)
class SpellAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'spellLevel', 'castingTime', 'range', 'duration')
    list_filter = ('spellLevel',)
    search_fields = ('name', 'description')


@admin.register(InventoryItem)
class InventoryItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'character', 'name', 'weight', 'quantity')
    search_fields = ('item__name',)


@admin.register(Purse)
class PurseAdmin(admin.ModelAdmin):
    list_display = ('id', 'copper', 'silver', 'gold', 'electrum', 'platinum')


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user', 'lvl', 'race', 'characterClass')
    list_filter = ('race', 'characterClass')
    search_fields = ('name', 'user__username')
    filter_horizontal = ('spells',)
    inlines = [
        InventoryItemInline,
        WeaponInline,
        PurseInline,
        CharacterCharacteristicsInline,
        PersonalisationInline,
        NotesInline,
        SpellSlotInline,
    ]


@admin.register(Cube)
class CubeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'sides')
    search_fields = ('name',)


@admin.register(Alignment)
class AlignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Weapon)
class WeaponAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'weight', 'characteristic', 'damage', 'amount', 'damage_type')
    search_fields = ('name',)


@admin.register(DamageType)
class DamageTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Personalisation)
class PersonalisationAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'background', 'height', 'weight', 'eyes', 'hair', 'skinColor',
        'age', 'alignment', 'ideals', 'appearance', 'origin', 'traits',
        'affections', 'weaknesses'
    )
    search_fields = ('id', )


@admin.register(Notes)
class NotesAdmin(admin.ModelAdmin):
    list_display = ('id', 'character', 'title', 'text')
    search_fields = ('title', 'text')
