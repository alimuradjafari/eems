// Global variables and functions for the management system
let currentEditingId = null;

document.addEventListener('DOMContentLoaded', function() {
    initializeDataTables();
    loadSampleData();
    setActiveNavLink();
});

function initializeDataTables() {
    console.log('System initialized');
}

function loadSampleData() {
    console.log('Loading sample data...');
}

function setActiveNavLink() {
    const currentPage = window.location.pathname.split('/').pop();
    const navLinks = document.querySelectorAll('.sidebar a');
    
    navLinks.forEach(link => {
        link.classList.remove('active');
        if (link.getAttribute('href').includes(currentPage)) {
            link.classList.add('active');
        }
    });
}

function showForm(formType) {
    document.getElementById('formModalLabel').textContent = 'Add New ' + formType;
    document.getElementById('dataForm').reset();
    currentEditingId = null;
    // Using Bootstrap modal - make sure Bootstrap JS is loaded
    if (typeof bootstrap !== 'undefined') {
        const modal = new bootstrap.Modal(document.getElementById('formModal'));
        modal.show();
    }
}

function editItem(id, type) {
    currentEditingId = id;
    document.getElementById('formModalLabel').textContent = 'Edit ' + type;
    if (typeof bootstrap !== 'undefined') {
        const modal = new bootstrap.Modal(document.getElementById('formModal'));
        modal.show();
    }
}

function deleteItem(id, type) {
    if (confirm(`Are you sure you want to delete this ${type}?`)) {
        console.log(`Deleting ${type} with ID: ${id}`);
        alert(`${type} deleted successfully`);
    }
}

function submitForm() {
    const formData = new FormData(document.getElementById('dataForm'));
    
    if (currentEditingId) {
        console.log('Updating item with ID:', currentEditingId);
        alert('Item updated successfully');
    } else {
        console.log('Adding new item');
        alert('Item added successfully');
    }
    
    if (typeof bootstrap !== 'undefined') {
        const modal = bootstrap.Modal.getInstance(document.getElementById('formModal'));
        modal.hide();
    }
}

function formatDate(dateString) {
    const options = { year: 'numeric', month: 'short', day: 'numeric' };
    return new Date(dateString).toLocaleDateString(undefined, options);
}

function calculateAge(dob) {
    const birthDate = new Date(dob);
    const today = new Date();
    let age = today.getFullYear() - birthDate.getFullYear();
    const monthDiff = today.getMonth() - birthDate.getMonth();
    
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < birthDate.getDate())) {
        age--;
    }
    
    return age;
}

function searchTable(tableId, searchInputId) {
    const input = document.getElementById(searchInputId);
    const filter = input.value.toUpperCase();
    const table = document.getElementById(tableId);
    const tr = table.getElementsByTagName("tr");

    for (let i = 0; i < tr.length; i++) {
        let td = tr[i].getElementsByTagName("td");
        let found = false;
        for (let j = 0; j < td.length; j++) {
            if (td[j]) {
                if (td[j].innerHTML.toUpperCase().indexOf(filter) > -1) {
                    found = true;
                    break;
                }
            }
        }
        if (found) {
            tr[i].style.display = "";
        } else {
            tr[i].style.display = "none";
        }
    }
}

function exportToPDF() {
    alert('Exporting to PDF...');
}

function exportToExcel() {
    alert('Exporting to Excel...');
}

function printTable(tableId) {
    const printContent = document.getElementById(tableId).outerHTML;
    const originalContent = document.body.innerHTML;
    
    document.body.innerHTML = printContent;
    window.print();
    document.body.innerHTML = originalContent;
    location.reload();
}