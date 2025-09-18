// script.js
document.addEventListener('DOMContentLoaded', function() {
    // DOM Elements
    const expenseForm = document.getElementById('expense-form');
    const editForm = document.getElementById('edit-form');
    const expenseList = document.getElementById('expense-list');
    const filterCategory = document.getElementById('filter-category');
    const filterDate = document.getElementById('filter-date');
    const modal = document.getElementById('edit-modal');
    const closeBtn = document.querySelector('.close');
    
    // Summary elements
    const totalAmountElement = document.getElementById('total-amount');
    const foodAmountElement = document.getElementById('food-amount');
    const transportationAmountElement = document.getElementById('transportation-amount');
    const hotelAmountElement = document.getElementById('hotel-amount');
    
    // Initialize expenses array
    let expenses = JSON.parse(localStorage.getItem('expenses')) || [];
    
    // Initialize the app
    renderExpenses();
    updateSummary();
    
    // Event Listeners
    expenseForm.addEventListener('submit', addExpense);
    editForm.addEventListener('submit', updateExpense);
    filterCategory.addEventListener('change', renderExpenses);
    filterDate.addEventListener('change', renderExpenses);
    closeBtn.addEventListener('click', () => modal.style.display = 'none');
    
    // Close modal when clicking outside
    window.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.style.display = 'none';
        }
    });
    
    // Functions
    
    // Add a new expense
    function addExpense(e) {
        e.preventDefault();
        
        const amount = parseFloat(document.getElementById('amount').value);
        const category = document.getElementById('category').value;
        const date = document.getElementById('date').value;
        const description = document.getElementById('description').value;
        
        if (!amount || !category || !date) {
            alert('Please fill in all required fields');
            return;
        }
        
        const newExpense = {
            id: Date.now(),
            amount,
            category,
            date,
            description
        };
        
        expenses.push(newExpense);
        saveToLocalStorage();
        renderExpenses();
        updateSummary();
        expenseForm.reset();
    }
    
    // Render expenses list
    function renderExpenses() {
        const categoryFilter = filterCategory.value;
        const dateFilter = filterDate.value;
        
        let filteredExpenses = [...expenses];
        
        // Apply category filter
        if (categoryFilter !== 'all') {
            filteredExpenses = filteredExpenses.filter(expense => expense.category === categoryFilter);
        }
        
        // Apply date filter
        if (dateFilter) {
            const [year, month] = dateFilter.split('-');
            filteredExpenses = filteredExpenses.filter(expense => {
                const expenseDate = new Date(expense.date);
                return expenseDate.getFullYear() === parseInt(year) && 
                       expenseDate.getMonth() + 1 === parseInt(month);
            });
        }
        
        // Sort by date (newest first)
        filteredExpenses.sort((a, b) => new Date(b.date) - new Date(a.date));
        
        // Clear the list
        expenseList.innerHTML = '';
        
        // Add each expense to the list
        filteredExpenses.forEach(expense => {
            const expenseElement = document.createElement('div');
            expenseElement.className = 'expense-item';
            expenseElement.innerHTML = `
                <div class="expense-details">
                    <div class="expense-category">${expense.category}</div>
                    <div class="expense-description">${expense.description || 'No description'}</div>
                    <div class="expense-date">${formatDate(expense.date)}</div>
                </div>
                <div class="expense-amount">$${expense.amount.toFixed(2)}</div>
                <div class="expense-actions">
                    <button class="btn btn-edit" data-id="${expense.id}">Edit</button>
                    <button class="btn btn-delete" data-id="${expense.id}">Delete</button>
                </div>
            `;
            
            expenseList.appendChild(expenseElement);
        });
        
        // Add event listeners to edit and delete buttons
        document.querySelectorAll('.btn-edit').forEach(btn => {
            btn.addEventListener('click', openEditModal);
        });
        
        document.querySelectorAll('.btn-delete').forEach(btn => {
            btn.addEventListener('click', deleteExpense);
        });
    }
    
    // Open edit modal
    function openEditModal(e) {
        const id = parseInt(e.target.dataset.id);
        const expense = expenses.find(expense => expense.id === id);
        
        if (expense) {
            document.getElementById('edit-id').value = expense.id;
            document.getElementById('edit-amount').value = expense.amount;
            document.getElementById('edit-category').value = expense.category;
            document.getElementById('edit-date').value = expense.date;
            document.getElementById('edit-description').value = expense.description || '';
            
            modal.style.display = 'block';
        }
    }
    
    // Update expense
    function updateExpense(e) {
        e.preventDefault();
        
        const id = parseInt(document.getElementById('edit-id').value);
        const amount = parseFloat(document.getElementById('edit-amount').value);
        const category = document.getElementById('edit-category').value;
        const date = document.getElementById('edit-date').value;
        const description = document.getElementById('edit-description').value;
        
        if (!amount || !category || !date) {
            alert('Please fill in all required fields');
            return;
        }
        
        const index = expenses.findIndex(expense => expense.id === id);
        
        if (index !== -1) {
            expenses[index] = {
                ...expenses[index],
                amount,
                category,
                date,
                description
            };
            
            saveToLocalStorage();
            renderExpenses();
            updateSummary();
            modal.style.display = 'none';
        }
    }
    
    // Delete expense
    function deleteExpense(e) {
        if (confirm('Are you sure you want to delete this expense?')) {
            const id = parseInt(e.target.dataset.id);
            expenses = expenses.filter(expense => expense.id !== id);
            saveToLocalStorage();
            renderExpenses();
            updateSummary();
        }
    }
    
    // Update summary
    function updateSummary() {
        const total = expenses.reduce((sum, expense) => sum + expense.amount, 0);
        const foodTotal = expenses.reduce((sum, expense) => 
            expense.category === 'Food' ? sum + expense.amount : sum, 0);
        const transportationTotal = expenses.reduce((sum, expense) => 
            expense.category === 'Transportation' ? sum + expense.amount : sum, 0);
        const hotelTotal = expenses.reduce((sum, expense) => 
            expense.category === 'Hotel' ? sum + expense.amount : sum, 0);
        
        totalAmountElement.textContent = `$${total.toFixed(2)}`;
        foodAmountElement.textContent = `$${foodTotal.toFixed(2)}`;
        transportationAmountElement.textContent = `$${transportationTotal.toFixed(2)}`;
        hotelAmountElement.textContent = `$${hotelTotal.toFixed(2)}`;
    }
    
    // Save to localStorage
    function saveToLocalStorage() {
        localStorage.setItem('expenses', JSON.stringify(expenses));
    }
    
    // Helper function to format date
    function formatDate(dateString) {
        const options = { year: 'numeric', month: 'short', day: 'numeric' };
        return new Date(dateString).toLocaleDateString(undefined, options);
    }
    
    // Set today's date as default in the form
    document.getElementById('date').valueAsDate = new Date();
});