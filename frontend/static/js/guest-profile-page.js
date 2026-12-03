async function editGuestDetails() {
    event.preventDefault()

    let first_name = document.querySelector("#guest-details-first-name").value
    let last_name = document.querySelector("#guest-details-last-name").value
    let email = document.querySelector("#guest-details-email").value
    let phone = document.querySelector("#guest-details-phone").value

    response = await fetch("/api/edit-guest-details", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
        })
    })

    response_json = await response.json()

    console.log(response_json)

    if (response_json.code == 200) {
        window.location.reload()
    } else {
        console.log("Information incorrect, flashing error")
        flashMessage(response_json.message)
    }
}

async function changePassword() {
    event.preventDefault()

    let password = document.querySelector("#password").value
    let confirm_password = document.querySelector("#confirm-password").value

    if (password !== confirm_password) {
        flashMessage("Passwords must match")
    } else {
        response = await fetch("/api/update-guest-password", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                "password": password
            })
        })

        response_json = await response.json()

        console.log(response_json)

        if (response_json.code == 200) {
            window.location.reload()
        } else {
            console.log("Information incorrect, flashing error")
            flashMessage(response_json.message)
        }
    }
}