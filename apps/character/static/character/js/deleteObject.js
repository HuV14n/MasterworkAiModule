
    document.querySelectorAll(".delete-button").forEach(el => {
        el.addEventListener("click", function() {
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
        })
    });
