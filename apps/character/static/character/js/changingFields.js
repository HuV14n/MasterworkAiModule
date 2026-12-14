let timer;
const character = document.getElementById("page-info");

// Event listener for characteristic fields
document.querySelectorAll(".characteristic-value").forEach(characteristic => {
    characteristic.addEventListener('input', function (){
        // Clears any outstanding timer
    clearTimeout(timer);
    // Sets new timer that may or may not get cleared
    timer = setTimeout(() => {
        const name = this.id;
        const value = this.value;
        fetch("save/characteristic/",{
            method: "POST",
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({
                name: name,
                value: value,
            })
        }).then(response => response.json());
    }, 2000);
    });
});

// Event listener for statblocks
document.querySelectorAll(".stat-block-value").forEach(stat => {
    stat.addEventListener('input', function (){
    
    // Clears any outstanding timer
    clearTimeout(timer);
    // Sets new timer that may or may not get cleared
    timer = setTimeout(() => {
        const name = this.id;
        const value = this.value;
        fetch("save/statblock/",{
            method: "POST",
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({
                name: name,
                value: value,
            })
        }).then(response => response.json())
    }, 2000);
    });
});

// Event listener for statblocks
document.querySelectorAll(".info-field").forEach(info => {
    const value = info.querySelector(".input-field");
    value.addEventListener('input', function (){
        const name = this.id;
        const value = this.value;
        fetch("save/info/",{
            method: "POST",
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: JSON.stringify({
                name: name,
                value: value,
            })
        }).then(response => response.json()).then(data=>{

        });
    });
});

// Event listener for weapons
document.getElementById("weapons").querySelectorAll(".weapon").forEach(weapon => {
        weapon.querySelectorAll(".round-field").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const name = field.id;
                    const value = field.value;
                    const id = weapon.dataset.id;
                    fetch("save/abilitiesSectionField/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                            value: value,
                            section: "weapon"
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });
    });

// Event listener for abilities
document.getElementById("abilities").querySelectorAll(".ability").forEach(ability => {
        ability.querySelectorAll(".round-field").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const name = field.id;
                    const value = field.value;
                    const id = ability.dataset.id;
                    fetch("save/abilitiesSectionField/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                            value: value,
                            section: "ability"
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });
});

// Event listener for items
document.getElementById("inventory").querySelectorAll(".item").forEach(item => {
        item.querySelectorAll(".round-field").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const name = field.id;
                    const value = field.value;
                    const id = item.dataset.id;
                    fetch("save/item/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                            value: value,
                            section: "item"
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });
});

// Event listener for coins
document.getElementById("inventory").querySelectorAll(".coin").forEach(item => {
        item.querySelectorAll(".input-no-bg").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const name = field.parentElement.id;
                    const value = field.value;
                    fetch("save/purse/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            name: name,
                            value: value,
                            section: "coin"
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });
});

// Event listener for personalization inputs
document.getElementById("personality").querySelectorAll(".uppertext").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const name = field.parentElement.id;
                    const value = field.value;
                    const section = "text"

                    fetch("save/personalization/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            name: name,
                            value: value,
                            section: section
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });

// Event listener for personalization inputs
document.getElementById("personality").querySelectorAll(".text-area-field").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const name = field.parentElement.id;
                    const value = field.value;
                    const section = "areatext"

                    fetch("save/personalization/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            name: name,
                            value: value,
                            section: section
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });

// Event listener for personalization note title
document.getElementById("notes").querySelectorAll(".field-title").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const id = field.parentElement.dataset.id;
                    const name = field.id;
                    const value = field.value;

                    fetch("save/note/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                            value: value
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });

// Event listener for personalization note text
document.getElementById("notes").querySelectorAll(".text-area-field").forEach(field => {
            field.addEventListener('input', function (){
                // Clears any outstanding timer
                clearTimeout(timer);
                // Sets new timer that may or may not get cleared
                timer = setTimeout(() => {
                    const id = field.parentElement.dataset.id;
                    const name = field.id;
                    const value = field.value;

                    fetch("save/note/",{
                        method: "POST",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                            value: value
                        })
                    }).then(response => response.json()).then(data=>{

                    });
                }, 2000);
            });
        });