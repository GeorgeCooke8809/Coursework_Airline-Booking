async function editGuestDetails(guest_id) {
    event.preventDefault()

    let first_name = document.querySelector("#guest-details-first-name").value
    let last_name = document.querySelector("#guest-details-last-name").value
    let email = document.querySelector("#guest-details-email").value
    let phone = document.querySelector("#guest-details-phone").value
    let password = document.querySelector("#guest-details-password").value

    response = await fetch("/api/edit-guest-details", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            "guestID": guest_id,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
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

async function newCompanion(guest_id) { //nSends a create companion call to the API then adds companion to available companion list without refreshing page - different from the one in the seat page because it redirects to different page and attaches guest_id // ? Could probably merge these into one standard function
    event.preventDefault()

    let name = document.querySelector("#add-companion-passport-name").value
    let pass_no = document.querySelector("#add-companion-passport-number").value
    let nationality = document.querySelector("#add-companion-passport-nationality").value
    let authority = document.querySelector("#add-companion-passport-authority").value
    let pass_exp = document.querySelector("#add-companion-passport-expiry").value
    let dob = document.querySelector("#add-companion-passport-dob").value
    let pass_sex = document.querySelector("#add-companion-passport-sex").value

    response = await fetch("/api/create-companion", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            "guestID": guest_id,
            "passport_name": name,
            "passport_expiry": pass_exp,
            "passport_number": pass_no,
            "dob": dob,
            "nationality": nationality,
            "passport_sex": pass_sex,
            "passport_authority": authority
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