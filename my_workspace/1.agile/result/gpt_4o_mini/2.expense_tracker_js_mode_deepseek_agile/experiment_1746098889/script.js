// script.js
// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    loadCategories();
    loadExpenses();
});

// Load categories from localStorage
function loadCategories() {
    const categories = JSON.parse(localStorage.getItem('categories')) || [];
    const categorySelect = document.getElementById('category');
    
    categories.forEach(category => {
        const option = document.createElement('option');
        option.value = category.id;
        option.textContent = category.name;
        categorySelect.appendChild(option);
    });
}

// Load expenses from localStorage and display them
function loadExpenses() {
    const expenses = JSON.parse(localStorage.getItem('expenses')) || [];
    // Here you would typically update the dashboard and charts with the expenses
    updateDashboard(expenses);
}

// Update the dashboard with expenses
function updateDashboard(expenses) {
    const summary = document.getElementById('summary');
    const totalExpenses = expenses.reduce((total, expense) => total + expense.amount, 0);
    summary.textContent = `Total Expenses: $${totalExpenses.toFixed(2)}`;
    
    // Here you would also update the chart with the expenses data
}

// Handle form submission to add a new expense
document.getElementById('form').addEventListener('submit', function(event) {
    event.preventDefault();
    
    const amount = parseFloat(document.getElementById('amount').value);
    const category = document.getElementById('category').value;
    const date = document.getElementById('date').value;
    const description = document.getElementById('description').value;

    const newExpense = {
        id: Date.now().toString(), // Unique ID based on timestamp
        amount,
        category,
        date,
        description
    };

    saveExpense(newExpense);
});

// Save expense to localStorage
function saveExpense(expense) {
    const expenses = JSON.parse(localStorage.getItem('expenses')) || [];
    expenses.push(expense);
    localStorage.setItem('expenses', JSON.stringify(expenses));
    loadExpenses(); // Refresh the expenses displayed
}