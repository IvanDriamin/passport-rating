function convertCurrency() {
    let amount = document.getElementById('amount1').value;
    let from = document.getElementById('currency1').value;
    let to = document.getElementById('currency2').value;

    fetch(`https://open.er-api.com/v6/latest/${from}`)
        .then((res) => res.json())
        .then((data) => {
            let rate = data.rates[to];
            let result = amount * rate;
            document.getElementById('amount2').value = result.toFixed(2);
        });
}
