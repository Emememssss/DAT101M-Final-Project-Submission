// For future reference: There was initial bug on dropdown where the position is absolute position and tooltip is truncated; This was a bug fix for that

// Fix Dash DataTable tooltip: position near cursor, flip above if near viewport bottom.
document.addEventListener('mousemove', function (e) {
    setTimeout(function () {
        var tooltip = document.querySelector('.dash-table-tooltip');
        if (!tooltip) return;

        var computed = window.getComputedStyle(tooltip);
        if (computed.display === 'none' || computed.visibility === 'hidden') return;

        var x = e.clientX;
        var y = e.clientY;
        var h = tooltip.offsetHeight;
        var w = tooltip.offsetWidth;
        var vpH = window.innerHeight;
        var vpW = window.innerWidth;

        var top = y + 16;
        var left = x + 16;

        // Flip above cursor if tooltip would overflow viewport bottom
        if (top + h > vpH - 10) {
            top = y - h - 8;
        }

        // Clamp to viewport
        top = Math.max(10, top);
        left = Math.min(left, vpW - w - 10);
        left = Math.max(10, left);

        tooltip.style.top = top + 'px';
        tooltip.style.left = left + 'px';
    }, 0);
});
