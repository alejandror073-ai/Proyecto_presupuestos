document.addEventListener('DOMContentLoaded', function () {

    console.log("presupuesto.js cargado correctamente");

    // ======================================================
    // 1) LÓGICA TABLA SERVICIOS (filas + totales)
    // ======================================================
    const tabla = document.getElementById('tabla-servicios');
    const tbody = tabla ? tabla.querySelector('tbody') : null;

    const btnAgregar = document.getElementById('btn-agregar-fila');
    const btnQuitar  = document.getElementById('btn-quitar-fila');

    const valorNeto  = document.getElementById('valor-neto');
    const valorIva   = document.getElementById('valor-iva');
    const valorTotal = document.getElementById('valor-total');

    function formatear(num) {
        return '$' + num.toLocaleString('es-CL');
    }

    function recalcular() {
        if (!tbody) return;

        let neto = 0;

        tbody.querySelectorAll('tr').forEach(fila => {
            const cantidad = parseFloat(fila.querySelector('.campo-cantidad').value) || 0;
            const precio   = parseFloat(fila.querySelector('.campo-precio').value) || 0;

            const subtotal = cantidad * precio;
            neto += subtotal;

            fila.querySelector('.subtotal').textContent = formatear(subtotal);
        });

        const iva   = Math.round(neto * 0.19);
        const total = neto + iva;

        if (valorNeto)  valorNeto.textContent  = formatear(neto);
        if (valorIva)   valorIva.textContent   = formatear(iva);
        if (valorTotal) valorTotal.textContent = formatear(total);
    }

    if (tbody) {
        tbody.addEventListener('input', function (e) {
            if (e.target.classList.contains('campo-cantidad') ||
                e.target.classList.contains('campo-precio')) {
                recalcular();
            }
        });
    }

    if (btnAgregar && tbody) {
        btnAgregar.addEventListener('click', function () {
            const fila = tbody.querySelector('tr').cloneNode(true);

            fila.querySelectorAll('input').forEach(input => {
                if (input.classList.contains('campo-cantidad') ||
                    input.classList.contains('campo-precio')) {
                    input.value = 0;
                } else {
                    input.value = '';
                }
            });

            fila.querySelector('.subtotal').textContent = '$0';
            tbody.appendChild(fila);
            recalcular();
        });
    }

    if (btnQuitar && tbody) {
        btnQuitar.addEventListener('click', function () {
            const filas = tbody.querySelectorAll('tr');
            if (filas.length > 1) {
                filas[filas.length - 1].remove();
                recalcular();
            }
        });
    }

    // cálculo inicial
    recalcular();


    // ======================================================
    // 2) PDF CON LOGO AJUSTADO
    // ======================================================
    const btnPDF = document.getElementById("btn-pdf");

    /**
     * Dibuja el logo si existe y llama al callback con:
     *  - tieneLogo: true/false
     *  - bottomY : posición Y donde termina el logo (para empezar los datos debajo)
     */
    function agregarLogoSiExiste(doc, callback) {
        const imgDom = document.getElementById('logo-empresa');

        // Si no hay imagen en la página, seguimos sin logo
        if (!imgDom || !imgDom.src) {
            callback(false, 20); // 20 es un top “normal”
            return;
        }

        const logo = new Image();
        logo.crossOrigin = "Anonymous";

        logo.onload = function () {
            try {
                // Pasamos la imagen a dataURL para jsPDF
                const canvas = document.createElement('canvas');
                canvas.width  = logo.naturalWidth;
                canvas.height = logo.naturalHeight;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(logo, 0, 0);
                const dataURL = canvas.toDataURL('image/png');

                // Tamaño máximo que queremos en el PDF
                const maxWidth  = 45; // ancho máximo en mm
                const maxHeight = 30; // alto máximo en mm

                let imgWidth  = logo.naturalWidth;
                let imgHeight = logo.naturalHeight;

                // Escalamos manteniendo proporción
                const ratio = Math.min(maxWidth / imgWidth, maxHeight / imgHeight);
                imgWidth  = imgWidth  * ratio;
                imgHeight = imgHeight * ratio;

                const x = 15;   // margen izquierdo
                const y = 18;   // margen superior

                doc.addImage(dataURL, 'PNG', x, y, imgWidth, imgHeight);

                const bottomY = y + imgHeight; // hasta dónde llega el logo
                callback(true, bottomY);
            } catch (err) {
                console.warn("No se pudo procesar el logo en el PDF:", err);
                callback(false, 20);
            }
        };

        logo.onerror = function () {
            console.warn("Error al cargar el logo, se genera PDF sin logo.");
            callback(false, 20);
        };

        logo.src = imgDom.src;
    }

    if (btnPDF) {
        btnPDF.addEventListener("click", function () {
            const { jsPDF } = window.jspdf;
            const doc = new jsPDF("p", "mm", "a4");

            // Primero intentamos poner el logo; después dibujamos todo lo demás
            agregarLogoSiExiste(doc, function (tieneLogo, bottomLogoY) {

                // =========================
                // ENCABEZADO Y CAJA PRINCIPAL
                // =========================

                // Posición Y de la caja de datos (debajo del logo si existe)
                const rectTop = tieneLogo ? (bottomLogoY + 8) : 35;

                // Título centrado arriba
                doc.setFontSize(18);
                doc.setFont("helvetica", "bold");
                doc.text("Presupuesto — A-R SERVICIOS", 105, 20, { align: "center" });

                // Datos del formulario
                const cliente   = document.querySelector('input[name="cliente"]').value || "";
                const Direccion = document.querySelector('input[name="Direccion"]').value || "";
                const correo    = document.querySelector('input[name="correo"]').value || "";

                const empresa   = document.querySelector('input[name="empresa"]').value || "";
                const telefono  = document.querySelector('input[name="telefono"]').value || "";
                const fecha     = document.querySelector('input[name="fecha"]').value || "";

                doc.setFontSize(12);
                doc.setFont("helvetica", "normal");

                // Caja que encierra datos de cliente + empresa
                doc.roundedRect(10, rectTop, 190, 30, 3, 3);

                const linea1 = rectTop + 8;
                const linea2 = rectTop + 15;
                const linea3 = rectTop + 22;

                // Lado izquierdo (cliente)
                doc.text(`Cliente: ${cliente}`,      15, linea1);
                doc.text(`Dirección: ${Direccion}`,  15, linea2);
                doc.text(`Correo: ${correo}`,        15, linea3);

                // Lado derecho (empresa)
                doc.text(`Empresa: ${empresa}`,      115, linea1);
                doc.text(`Teléfono: ${telefono}`,    115, linea2);
                doc.text(`Fecha: ${fecha}`,          115, linea3);

                // =========================
                // TABLA SERVICIOS
                // =========================
                let filas = [];
                document.querySelectorAll("#tabla-servicios tbody tr").forEach(fila => {
                    filas.push([
                        fila.querySelector('input[name="descripcion[]"]').value || "",
                        fila.querySelector('input[name="cantidad[]"]').value || "0",
                        fila.querySelector('input[name="precio[]"]').value || "0",
                        fila.querySelector('.subtotal').textContent || "$0"
                    ]);
                });

                doc.autoTable({
                    startY: rectTop + 38,            // debajo de la caja de datos
                    head: [["Descripción", "Cantidad", "Precio", "Subtotal"]],
                    body: filas,
                    theme: "striped",
                    styles: { fontSize: 11 },
                    headStyles: { fillColor: [23, 162, 184] }, // celeste
                    margin: { left: 10, right: 10 }
                });

                // =========================
                // TOTALES
                // =========================
                let y = doc.lastAutoTable.finalY + 12;

                const neto  = document.getElementById("valor-neto").textContent || "$0";
                const iva   = document.getElementById("valor-iva").textContent || "$0";
                const total = document.getElementById("valor-total").textContent || "$0";

                doc.setFont("helvetica", "bold");
                doc.text(`Valor Neto: ${neto}`,   200, y,      { align: "right" });
                doc.text(`IVA (19%): ${iva}`,     200, y + 8,  { align: "right" });
                doc.text(`TOTAL: ${total}`,       200, y + 16, { align: "right" });

                doc.save("presupuesto.pdf");
            });
        });
    }

});
