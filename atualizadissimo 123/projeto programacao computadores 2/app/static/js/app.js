document.querySelectorAll("input[name='placa']").forEach((input) => {
    input.addEventListener("input", () => {
        input.value = input.value.toUpperCase();
    });
});
