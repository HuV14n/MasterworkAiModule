from apps.character.models import CharacterCharacteristics, Personalisation


def get_character_context(character):
    profile = []

    def add_section(title, values):
        values = [
            str(value) for value in values if value is not None and str(value).strip()
        ]

        if values:
            profile.append(f"{title}:\n" + "\n".join(values))

    # Основна інформація
    add_section(
        "Основна інформація",
        [
            f"Ім'я: {character.name}",
            f"Рівень: {character.lvl}",
            f"Раса: {character.race.name if character.race else 'Не вказано'}",
            f"Клас: {character.characterClass.name if character.characterClass else 'Не вказано'}",
        ],
    )

    # Основні характеристики
    try:
        stats = character.characteristics
    except CharacterCharacteristics.DoesNotExist:
        stats = None

    if stats:
        add_section(
            "Характеристики",
            [
                f"Сила: {stats.strengthValue}",
                f"Спритність: {stats.dexterityValue}",
                f"Статура: {stats.constitutionValue}",
                f"Інтелект: {stats.intelligenceValue}",
                f"Мудрість: {stats.wisdomValue}",
                f"Харизма: {stats.charismaValue}",
            ],
        )

    # Особистість і передісторія
    try:
        personality = character.Personalization
    except Personalisation.DoesNotExist:
        personality = None

    if personality:
        add_section(
            "Особистість та передісторія",
            [
                f"Передісторія: {personality.background}",
                f"Світогляд: {personality.alignment.name if personality.alignment else ''}",
                f"Ідеали: {personality.ideals}",
                f"Риси характеру: {personality.traits}",
                f"Прихильності: {personality.affections}",
                f"Слабкості: {personality.weaknesses}",
                f"Походження: {personality.origin}",
                f"Зовнішність: {personality.appearance}",
            ],
        )

    # Здібності раси
    if character.race:
        add_section(
            "Здібності раси",
            [
                f"{ability.name}: {ability.description}"
                for ability in character.race.abilities.all()
            ],
        )

    # Здібності класу
    if character.characterClass:
        add_section(
            "Здібності класу",
            [
                f"{ability.name}: {ability.description}"
                for ability in character.characterClass.abilities.all()
            ],
        )

    # Власні здібності персонажа
    add_section(
        "Власні здібності",
        [
            f"{ability.name}: {ability.description}"
            for ability in character.custom_abilities.all()
        ],
    )

    # Заклинання
    add_section(
        "Відомі заклинання",
        [
            f"{spell.name} (рівень {spell.spellLevel}): {spell.description}"
            for spell in character.spells.all()
        ],
    )

    # Інвентар
    add_section(
        "Інвентар",
        [f"{item.name} — кількість: {item.quantity}" for item in character.items.all()],
    )

    return "\n\n".join(profile)
