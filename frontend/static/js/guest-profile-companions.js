async function newCompanion() { // Sends a create companion call to the API then adds companion to available companion list without refreshing page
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
            "guestID": null,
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
        console.log("Information correct, reloading")
        window.location.reload()
    } else {
        console.log("Information incorrect, flashing error")
        flashMessage(response_json.message)
    }
}

async function favouriteCompanion(companion_id) {
    response = await fetch("/api/favourite-companion", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            "companionID": Number(companion_id)
        })
    })

    response_json = await response.json()

    console.log(response_json)

    if (response_json.code == 200) {
        console.log("Information correct, reloading")
        window.location.reload()
    } else {
        console.log("Information incorrect, flashing error")
        flashMessage(response_json.message)
    }
}

async function archiveCompanion(companion_id) {
    response = await fetch("/api/archive-companion", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            "companionID": Number(companion_id)
        })
    })

    response_json = await response.json()

    console.log(response_json)

    if (response_json.code == 200) {
        console.log("Information correct, reloading")
        window.location.reload()
    } else {
        console.log("Information incorrect, flashing error")
        flashMessage(response_json.message)
    }
}