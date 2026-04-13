var map = L.map('map').setView([28.61, 77.23], 5);
L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

let marker;

const cityInput = document.getElementById('city');
const suggestionsBox = document.getElementById('suggestions');

// AUTOCOMPLETE
cityInput.addEventListener('input', function () {

    document.getElementById('lat').value = "";
    document.getElementById('lon').value = "";

    let query = this.value.trim();

    if (query.length < 3) {
        suggestionsBox.innerHTML = "";
        return;
    }

    fetch('/geocode_suggest', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: query })
    })
        .then(res => res.json())
        .then(data => {

            suggestionsBox.innerHTML = "";

            data.forEach(place => {
                let div = document.createElement('div');
                div.innerText = place.display_name;

                div.onclick = function () {
                    selectLocation(place.display_name, place.lat, place.lon);
                };

                suggestionsBox.appendChild(div);
            });
        });
});

// ENTER KEY
cityInput.addEventListener('keydown', function (e) {
    if (e.key === "Enter") {
        e.preventDefault();
        let first = suggestionsBox.querySelector('div');
        if (first) first.click();
        else predict();
    }
});

function selectLocation(name, lat, lon) {

    cityInput.value = name;

    document.getElementById('lat').value = lat;
    document.getElementById('lon').value = lon;

    suggestionsBox.innerHTML = "";

    map.setView([lat, lon], 12);

    if (marker) map.removeLayer(marker);

    marker = L.marker([lat, lon]).addTo(map)
        .bindPopup(name)
        .openPopup();

    callPrediction(lat, lon);
}

// MAP CLICK
map.on('click', function (e) {

    let lat = e.latlng.lat;
    let lon = e.latlng.lng;

    fetch('/reverse', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ lat: lat, lon: lon })
    })
        .then(res => res.json())
        .then(data => {
            selectLocation(data.city || "Unknown", lat, lon);
        });
});

// GPS
function detectLocation() {
    navigator.geolocation.getCurrentPosition(function (pos) {
        selectLocation("My Location", pos.coords.latitude, pos.coords.longitude);
    });
}

// SEARCH
function predict() {

    let place = cityInput.value.trim();

    if (!place) {
        alert("Enter location!");
        return;
    }

    fetch('/geocode', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ place: place })
    })
        .then(res => res.json())
        .then(data => {
            if (data.error) return alert("Location not found");
            selectLocation(place, data.lat, data.lon);
        });
}

// FORECAST
function loadForecast(temp) {

    let days = ["Today", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Mon", "Tue"];
    let html = "";

    for (let i = 0; i < 10; i++) {
        let min = (temp - Math.random() * 5).toFixed(0);
        let max = (temp + Math.random() * 5).toFixed(0);

        html += `<div style="display:flex; justify-content:space-between;">
                    <span>${days[i]}</span>
                    <span>${min}° - ${max}°</span>
                 </div>`;
    }

    document.getElementById("forecastList").innerHTML = html;
}

// MAIN PREDICTION
function callPrediction(lat, lon) {

    fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            temp: 30,
            humidity: 50,
            wind: 10,
            lat: lat,
            lon: lon
        })
    })
        .then(res => res.json())
        .then(data => {

            document.getElementById('modernUI').style.display = "block";

            document.getElementById('resCity').innerText = data.city;
            document.getElementById('resTemp').innerText = data.final_prediction + "°C";

            document.getElementById('feels').innerText = data.feels_like + "°C";
            document.getElementById('visibility').innerText = data.visibility + " km";
            document.getElementById('pressure').innerText = data.pressure + " hPa";
            document.getElementById('humidity').innerText = data.humidity + "%";

            document.getElementById('aqi').innerText =
                data.aqi + " (" + data.aqi_status + ")";

            document.getElementById("compass").style.transform =
                `rotate(${data.wind_deg}deg)`;

            document.getElementById("windDir").innerText =
                data.wind_deg + "°";

            loadForecast(data.final_prediction);

            // BACKGROUND
            document.body.className = "";
            if (data.condition.includes("Rain")) document.body.classList.add("rain");
            else if (data.condition.includes("Cloud")) document.body.classList.add("clouds");
            else document.body.classList.add("clear");
        });
}