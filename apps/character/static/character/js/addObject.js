var weaponsEl = document.getElementById("weapons");

function addWeapon() {
    // Create a new weapon element
    var newWeapon = document.createElement("div");
    newWeapon.className = "weapon";

    fetch("add/weapon/", {
        method: "POST",
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            }
        }).then(response => response.json()).then(data=>{
            if(data.success){
                newWeapon.innerHTML = `
                    <input class="round-field" id="name" style="width: 27%" value="${data.name}" autocomplete="off">
                    <input class="round-field" id="char" style="width: 20%" value="${data.char}" autocomplete="off">
                    <input class="round-field" id="dmg" style="width: 20%" value="${data.dice}" autocomplete="off">
                    <input class="round-field" id="dmgt" style="width: 28%" value="${data.damage}" autocomplete="off">
                    <button class="delete-button" id="weapon" style="width: 5%">X</button>
                `;

                newWeapon.querySelector(".delete-button").addEventListener("click", function() {
                    const id = el.parentElement.dataset.id;
                    const name = el.id;
                    fetch("delete-object/".concat(name).concat("/"),{
                        method: "DELETE",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                        })
                    }).then(response => response.json()).then(data=>{
                        if(data.success){
                            el.parentElement.outerHTML = "";
                            el.parentElement.innerHTML = "";
                        } 
                    });
                });

                // Append the new weapon to the weapons list
                weaponsEl.appendChild(newWeapon);
            }
        });
}

var abbEl = document.getElementById("abbilities");

function addAbility() {
    // Create a new weapon element
    var newAbility = document.createElement("div");
    newAbility.className = "ability";

    fetch("add/ability/", {
        method: "POST",
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            }
        }).then(response => response.json()).then(data=>{
            if(data.success){
                newAbility.dataset.id = data.id;    
                newAbility.innerHTML = `
                    <input class="round-field" id="name" style="width: 30%; text-align: center;" value="${data.name}">
                    <input class="round-field" id="description" style="width: 65%; text-indent: 20px;" value="${data.description}">
                    <button class="delete-button" id="ability" style="width: 5%">X</button>
                `;

                // Append the new weapon to the weapons list
                abbEl.appendChild(newAbility);

                const selAbility = newAbility.querySelector(".delete-button");
                selAbility.addEventListener("click", function() {
                    const id = newAbility.dataset.id;
                    const name = selAbility.id;
                    fetch("delete-object/".concat(name).concat("/"),{
                        method: "DELETE",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                        })
                    }).then(response => response.json()).then(data=>{
                        if(data.success){
                            newAbility.outerHTML = "";
                            newAbility.innerHTML = "";
                        } 
                    });
                });
            }
        });
}


var itemEl = document.getElementById("items");

function addItem() {
    // Create a new weapon element
    var newItem = document.createElement("div");
    newItem.className = "item";

    fetch("add/item/", {
        method: "POST",
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            }
        }).then(response => response.json()).then(data=>{
            if(data.success){
                newItem.dataset.id = data.id;    
                newItem.innerHTML = `
                    <input class="round-field" value="${data.name} - ${data.quantity}x" autocomplete="off"> 
                    <button class="delete-button" id="item">X</button>
                `;

                // Append the new weapon to the weapons list
                itemEl.appendChild(newItem);

                const selItem = newItem.querySelector(".delete-button");
                selItem.addEventListener("click", function() {
                    const id = newItem.dataset.id;
                    const name = selItem.id;
                    fetch("delete-object/".concat(name).concat("/"),{
                        method: "DELETE",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                        })
                    }).then(response => response.json()).then(data=>{
                        if(data.success){
                            newItem.outerHTML = "";
                            newItem.innerHTML = "";
                        } 
                    });
                });
            }
        });
}

var noteEl = document.getElementById("notes-items");

function addNote() {
    // Create a new weapon element
    var newNote = document.createElement("div");
    newNote.className = "text-field";

    fetch("add/note/", {
        method: "POST",
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken'),
            }
        }).then(response => response.json()).then(data=>{
            if(data.success){
                newNote.dataset.id = data.id;    
                newNote.innerHTML = `
                    <input class="field-title" id="title" value="${note.title}" autocomplete="off">
                    <textarea class="text-area-field" id="text" value="${note.text}" autocomplete="off"> ${note.text} </textarea>
                    <button class="delete-button" id="note">Видалити запис</button>
                `;

                // Append the new weapon to the weapons list
                noteEl.appendChild(newNote);

                const selItem = newNote.querySelector(".delete-button");
                selItem.addEventListener("click", function() {
                    const id = newNote.dataset.id;
                    const name = selItem.id;
                    fetch("delete-object/".concat(name).concat("/"),{
                        method: "DELETE",
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify({
                            id: id,
                            name: name,
                        })
                    }).then(response => response.json()).then(data=>{
                        if(data.success){
                            newNote.outerHTML = "";
                            newNote.innerHTML = "";
                        } 
                    });
                });
            }
        });
}