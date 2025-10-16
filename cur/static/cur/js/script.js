function disp(){
  alert("Java");
}




// function for the child row content
  function format ( d ) {
    // yaha aap koi bhi extra details dikha sakte hain
    return '<table cellpadding="5" cellspacing="0" border="0" style="padding-left:50px;">'+
        '<tr>'+
            '<td>Detailed breakdown:</td>'+
            '<td>More info about '+d[1]+'</td>'+
        '</tr>'+
    '</table>';
  }

  $(document).ready(function() {
    var table = $('#kpi-table').DataTable({
      "columns": [
        { "orderable": false },
        null,
        null,
        null,
        null
      ],
      "order": [[1, 'asc']]
    });

    // Add event listener for opening and closing details
    $('#kpi-table tbody').on('click', 'td.details-control', function () {
      var tr = $(this).closest('tr');
      var row = table.row( tr );

      if ( row.child.isShown() ) {
        // this row is already open - close it
        row.child.hide();
        tr.removeClass('shown');
      }
      else {
        // open this row
        row.child( format(row.data()) ).show();
        tr.addClass('shown');
      }
    } );
  });



// This is for barchart Chart of dashboard.html
(function(){
  const labels = window.statusLabels || [];
  const data   = window.statusData   || [];

  if (!labels.length || !data.length) return;

  // simple color generator (same length as data)
  function makeColors(n){
    const cols = [];
    for(let i=0;i<n;i++){
      const hue = Math.round((220 / Math.max(n,1)) * i); // blue-ish gradient
      cols.push(`hsl(${hue} 70% 50% / 0.9)`);
    }
    return cols;
  }

  const ctx = document.getElementById('statusBarChart');
  if (!ctx) return;
  const colors = makeColors(labels.length);

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Count',
        data: data,
        backgroundColor: colors,
        borderRadius: 6,
        maxBarThickness: 48
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: { duration: 800, easing: 'easeOutQuart' },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (context) => `${context.dataset.label}: ${context.parsed.y}`
          }
        }
      },
      scales: {
        x: {
          ticks: { autoSkip: false },
          grid: { display: false }
        },
        y: {
          beginAtZero: true,
          grid: { color: '#eee' },
          ticks: { precision:0 }
        }
      }
    }
  });
})();

// ###################################################################################################################################
// This jQuery for Search button for "Excrow Name", "Processor Name" and "Lender Name"

(function($){
  $(function(){
    // init each select2 (make sure IDs exist)
    $('#{{ form.Escrow_Name.id_for_label }}').select2({ width:'100%', placeholder:'Choose...', allowClear:true });
    $('#{{ form.Processor_Name.id_for_label }}').select2({ width:'100%', placeholder:'Choose...', allowClear:true });
    $('#{{ form.Lender_Name.id_for_label }}').select2({ width:'100%', placeholder:'Choose...', allowClear:true });

    // bind each button to only open its corresponding select
    $('#escrow-search-btn').on('click', function(e){
      e.preventDefault();
      $('#{{ form.Escrow_Name.id_for_label }}').select2('open');
    });
    $('#processor-search-btn').on('click', function(e){
      e.preventDefault();
      $('#{{ form.Processor_Name.id_for_label }}').select2('open');
    });
    $('#lender-search-btn').on('click', function(e){
      e.preventDefault();
      $('#{{ form.Lender_Name.id_for_label }}').select2('open');
    });
  });
})(jQuery);

// ###################################################################################################################################
// Drop down invoice download

document.addEventListener('DOMContentLoaded', function () {
  // mapping of product -> allowed companies (when Invoice To == "Client")
  const MAP = {
    "Title365": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
    "Empower": ["Empower"],
    "OCLS": ["OCLS"],
    "Mortgage Connect": ["Better CVT","Better Pipeline","Chase CVT", "Chase Pipeline", "Freedom CVT", "Freedom Pipeline","Lakeview CVT","Lakeview Pipeline","Newrez CVT","Newrez Pipeline","SpringEQ CVT","SpringEQ Pipeline"]
  };

  const invoiceEl = document.getElementById('invoiceTo');
  const productEl = document.getElementById('product');
  const companyEl = document.getElementById('company');

  function resetCompany() {
    companyEl.innerHTML = '<option value="">Choose Lender...</option>';
  }

  function setCompanyOptions(list) {
    resetCompany();
    list.forEach(val => {
      const opt = document.createElement('option');
      opt.value = val;
      opt.textContent = val;
      companyEl.appendChild(opt);
    });
  }

  function updateCompanyOptions() {
    const inv = (invoiceEl.value || '').trim();
    const prod = (productEl.value || '').trim();

    // Only filter when InvoiceTo == "Client" and product mapping exists
    if (inv === 'Client' && MAP[prod]) {
      setCompanyOptions(MAP[prod]);
    } else {
      // fallback: show full list (or keep placeholder only)
      resetCompany();
      // If you want the full list when not filtering, uncomment below and provide the full array:
      // const full = ["Mr. Cooper","HELOC","SpringEQ","Originations","Chase CVT","Chase Pipeline","Freedom CVT","Freedom Pipeline"];
      // setCompanyOptions(full);
    }

    // if currently selected company is not in allowed set, clear selection
    const current = companyEl.value;
    if (current) {
      const allowed = Array.from(companyEl.options).map(o => o.value);
      if (!allowed.includes(current)) {
        companyEl.value = '';
      }
    }
  }

  // wire events
  invoiceEl.addEventListener('change', updateCompanyOptions);
  productEl.addEventListener('change', updateCompanyOptions);

  // run once on load (in case form prefilled)
  updateCompanyOptions();
});

////////////////Generating invoice////////////////

document.addEventListener('DOMContentLoaded', function() {
  const PRODUCT_MAP = {
    "Title365": ["Mr. Cooper", "HELOC", "SpringEQ", "Originations"],
    "Mortgage Connect": [
      "Better CVT","Better Pipeline","Chase CVT","Chase Pipeline",
      "Freedom CVT","Freedom Pipeline","Newrez CVT","Newrez Pipeline",
      "Lakeview CVT","Lakeview Pipeline","SpringEQ CVT","SpringEQ Pipeline"
    ],
    "Empower": ["Empower"],
    "OCLS": ["OCLS"]
  };

  const form = document.getElementById('invoice-filter-form');
  const invoiceToEl = document.getElementById('invoiceTo');
  const productEl = document.getElementById('product');
  const companyEl = document.getElementById('company');
  const statusEl = document.getElementById('status');
  const fromEl = form.querySelector('input[name="invoice_from"]');
  const toEl = form.querySelector('input[name="invoice_to"]');
  const filterError = document.getElementById('filter-error');

  // Ensure a single hidden export input INSIDE the form (create once).
  let expInput = form.querySelector('input[name="export"]');
  if (!expInput) {
    expInput = document.createElement('input');
    expInput.type = 'hidden';
    expInput.name = 'export';
    expInput.value = '';
    form.appendChild(expInput);
  }

  // Helper — build company options
  function populateCompanyOptions(labels, preserveSelected=true) {
    const prevSelected = new Set(Array.from(companyEl.selectedOptions).map(o => o.value));
    companyEl.innerHTML = '';
    if (!labels || labels.length === 0) {
      const opt = document.createElement('option');
      opt.value = '';
      opt.textContent = '-- select product (or company) --';
      opt.disabled = true;
      opt.selected = true;
      companyEl.appendChild(opt);
      companyEl.disabled = true;
      return;
    }
    labels.forEach(lbl => {
      const opt = document.createElement('option');
      opt.value = lbl;
      opt.textContent = lbl;
      if (preserveSelected && prevSelected.has(lbl)) opt.selected = true;
      companyEl.appendChild(opt);
    });
    companyEl.disabled = false;
  }

  // Determine mapped companies
  function getCompaniesFor(product) {
    if (!product) return [];
    return PRODUCT_MAP[product] || [];
  }

  // Update companies depending on product
  function updateCompaniesOnUI() {
    const product = productEl.value;
    const mapped = getCompaniesFor(product);

    // If product is disabled (because InvoiceTo !== Client), show placeholder
    if (productEl.disabled) {
      populateCompanyOptions([], false);
      return;
    }

    // If page loaded with some companies already selected server-side, keep them.
    const anySelectedServerSide = Array.from(companyEl.options).some(opt => opt.selected && opt.value);

    if (anySelectedServerSide) {
      if (product && mapped.length) {
        // Intersect preserved selections with mapped; if none, show mapped list
        const preserved = Array.from(companyEl.selectedOptions).map(o=>o.value)
                             .filter(v => mapped.indexOf(v) !== -1);
        if (preserved.length) {
          populateCompanyOptions(mapped, true);
          // keep those preserved selected
        } else {
          populateCompanyOptions(mapped, false);
        }
      } else {
        // Keep server-side options as-is only if product not selected.
        if (!product) {
          // If server preselected but product empty, leave full list (do nothing)
          return;
        } else {
          populateCompanyOptions([], false);
        }
      }
    } else {
      // No server-side preselection: apply mapping or placeholder
      if (product && mapped.length) {
        populateCompanyOptions(mapped, false);
      } else {
        populateCompanyOptions([], false);
      }
    }
  }

  // Show/hide product select depending on InvoiceTo value
  function updateProductVisibility() {
    const invoiceTo = invoiceToEl.value;
    if (invoiceTo === 'Client') {
      productEl.disabled = false;
      productEl.classList.remove('disabled');
    } else {
      // disable and clear product + companies if not Client
      productEl.value = '';
      productEl.disabled = true;
      // reset companies to placeholder
      populateCompanyOptions([], false);
    }
  }

  // initial setup
  updateProductVisibility();
  updateCompaniesOnUI();

  // --- SAFETY: ensure clicking the visible SUBMIT button never triggers export download ---
  // Clear export flag immediately when user clicks normal submit button (prevents accidental download)
  (function preventSubmitFromTriggeringExport() {
    // find the submit button that targets this form (your button has form="invoice-filter-form")
    const submitBtn = document.querySelector('button[form="invoice-filter-form"][type="submit"]');
    if (submitBtn) {
      submitBtn.addEventListener('click', function () {
        // clear export flag immediately
        if (expInput) expInput.value = '';
        // also hide any visible error (optional cleanup)
        if (filterError) {
          filterError.classList.add('d-none');
          filterError.textContent = '';
        }
        // also remove dataset export flag if used elsewhere
        try { delete form.dataset.exporting; } catch(e) {}
      }, { passive: true });
    }
  })();

  // events
  invoiceToEl.addEventListener('change', function() {
    updateProductVisibility();
    // when InvoiceTo changes, update companies too
    updateCompaniesOnUI();
  });

  productEl.addEventListener('change', function() {
    updateCompaniesOnUI();
  });

  // validation logic (same rules server-side)
  function validateForm() {
    const invoiceTo = invoiceToEl.value.trim();
    const product = productEl.value.trim();
    const selectedCompanies = Array.from(companyEl.selectedOptions).map(o => o.value).filter(v=>v);
    const status = statusEl.value.trim();
    const dateFrom = fromEl.value.trim();
    const dateTo = toEl.value.trim();

    // If user explicitly selected companies, allow submit/export
    if (selectedCompanies.length > 0) return { ok: true };

    // If invoiceTo + product path, require status and both dates
    if (invoiceTo && product) {
      if (!status) return { ok: false, msg: 'Please select Choose Status before submitting.' };
      if (!dateFrom || !dateTo) return { ok: false, msg: 'Please select both Invoice From and Invoice To dates before submitting.' };
    }
    return { ok: true };
  }

  // When icons call this, they want a download — set export hidden input value and submit.
  window.submitExport = function(format) {
    // hide any previous error
    if (filterError) {
      filterError.classList.add('d-none');
      filterError.textContent = '';
    }

    // run existing validation first (preserves your rules for Status/dates/company)
    const v = validateForm();
    if (!v.ok) {
      if (filterError) {
        filterError.textContent = v.msg || 'Please correct the form before exporting.';
        filterError.classList.remove('d-none');
      } else {
        alert(v.msg || 'Please correct the form before exporting.');
      }
      return;
    }

    // Extra strict requirement (as you requested):
    // before any PDF/CSV download ensure BOTH Invoice From and Invoice To are selected
    const dateFrom = fromEl.value ? fromEl.value.trim() : '';
    const dateTo = toEl.value ? toEl.value.trim() : '';
    if (!dateFrom || !dateTo) {
      const msg = 'Please select the Invoice From and Invoice To';
      if (filterError) {
        filterError.textContent = msg;
        filterError.classList.remove('d-none');
      } else {
        alert(msg);
      }
      return;
    }

    // all good -> set export value and submit
    expInput.value = format;
    form.submit();
  };

  // form submit handler — will run for both normal submit (Submit button) and programmatic submit (submitExport).
  form.addEventListener('submit', function(ev) {
    if (filterError) {
      filterError.classList.add('d-none');
      filterError.textContent = '';
    }

    const isExporting = !!expInput.value;
    const v = validateForm();

    if (!v.ok) {
      ev.preventDefault();
      // clear export value to avoid partial export
      expInput.value = '';
      if (filterError) {
        filterError.textContent = v.msg || 'Please correct the form.';
        filterError.classList.remove('d-none');
      } else {
        alert(v.msg || 'Please correct the form.');
      }
      return false;
    }

    if (!isExporting) {
      // Normal Submit: ensure there's NO export param (user clicked SUBMIT).
      expInput.value = '';
      return true;
    } else {
      // Exporting: allow submit to continue (server will return file).
      // Keep expInput value — server reads it. After short delay clear it client-side for cleanliness.
      setTimeout(() => { expInput.value = ''; }, 1000);
      return true;
    }
  });

});




