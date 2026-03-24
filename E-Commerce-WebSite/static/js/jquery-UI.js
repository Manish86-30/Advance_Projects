$(function() {
    // Set min/max from database or defaults
    const minPrice = parseInt($("#slider-range").data("min")) || 0;
    const maxPrice = parseInt($("#slider-range").data("max")) || 1000;

    // Get current price filter from URL
    const params = new URLSearchParams(window.location.search);
    const selectedMin = parseInt(params.get("min_price")) || minPrice;
    const selectedMax = parseInt(params.get("max_price")) || maxPrice;

    // Initialize slider
    $("#slider-range").slider({
        range: true,
        min: minPrice,
        max: maxPrice,
        values: [selectedMin, selectedMax],
        slide: function(event, ui) {
            $("#amount").val("$" + ui.values[0] + " - $" + ui.values[1]);
        }
    });

    $("#amount").val("$" + $("#slider-range").slider("values", 0) +
        " - $" + $("#slider-range").slider("values", 1));

    // Filter button click
    $(".filter_button").on("click", function() {
        const min_price = $("#slider-range").slider("values", 0);
        const max_price = $("#slider-range").slider("values", 1);

        // Preserve other query params like sort/show/page
        const url = new URL(window.location.href);
        url.searchParams.set("min_price", min_price);
        url.searchParams.set("max_price", max_price);
        window.location.href = url.toString();
    });
});