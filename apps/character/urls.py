from django.urls import path
from apps.character.views import (characters_view, character_view, create_character_view, delete_character_view, 
                                  save_characteristic, save_statblock, save_character_info, add_weapon, add_ability, save_abilities_field,
                                  delete_object, add_item,save_inventory_item, save_inventory_purse,save_personalization,
                                  add_note, save_note, export_character_view, import_character_view
                                  )
# from django.conf.urls import url
urlpatterns = [
    path('characters/', characters_view, name="characters"),
    path('character/<int:character_id>/', character_view, name="character"),
    path('character/<int:character_id>/export/', export_character_view, name='export_character'),
    path('character/create/', create_character_view, name="character creation"),
    path('character/import/', import_character_view, name='import_character'),
    path('character/delete/<int:character_id>', delete_character_view, name="character delete"),
    path('character/<int:character_id>/save/characteristic/', save_characteristic, name="save characteristic"),
    path('character/<int:character_id>/save/statblock/', save_statblock, name="save statblock"),
    path('character/<int:character_id>/save/info/', save_character_info, name="save character info"),
    path('character/<int:character_id>/save/item/', save_inventory_item, name="save character item"),
    path('character/<int:character_id>/save/purse/', save_inventory_purse, name="save character purse"),
    path('character/<int:character_id>/save/personalization/', save_personalization, name="save character purse"),
    path('character/<int:character_id>/save/note/', save_note, name="save character note"),
    path('character/<int:character_id>/add/weapon/', add_weapon, name="add weapon"),
    path('character/<int:character_id>/add/ability/', add_ability, name="add ability"),
    path('character/<int:character_id>/add/note/', add_note, name="add note"),
    path('character/<int:character_id>/add/item/', add_item, name="add item"),
    path('character/<int:character_id>/save/abilitiesSectionField/', save_abilities_field, name="add ability"),
    path('character/<int:character_id>/delete-object/<str:name>/', delete_object, name="delete_object"),
]