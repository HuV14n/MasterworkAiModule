from django import forms
from apps.character.models import Race, CharacterClass

class CharacterCreationForm(forms.Form):
    name = forms.CharField(label="Ім'я персонажа", widget=forms.TextInput(attrs={'class': 'text-input'}), max_length=15)
    race = forms.ModelChoiceField(label="Раса", queryset=Race.objects.all(), widget=forms.Select(attrs={'class': 'select-input'}))
    character_class = forms.ModelChoiceField(label="Клас", queryset=CharacterClass.objects.all(), widget=forms.Select(attrs={'class': 'select-input'}))
    strengthValue = forms.IntegerField(label="Сила", widget=forms.NumberInput(attrs={'class': 'number-input'}))
    dexterityValue = forms.IntegerField(label="Спритність", widget=forms.NumberInput(attrs={'class': 'number-input'}))
    constitutionValue = forms.IntegerField(label="Статура", widget=forms.NumberInput(attrs={'class': 'number-input'}))
    intelligenceValue = forms.IntegerField(label="Інтелект", widget=forms.NumberInput(attrs={'class': 'number-input'}))
    wisdomValue = forms.IntegerField(label="Мудрість", widget=forms.NumberInput(attrs={'class': 'number-input'}))
    charismaValue = forms.IntegerField(label="Харизма", widget=forms.NumberInput(attrs={'class': 'number-input'}))