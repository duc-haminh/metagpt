// script.js
class Expense {
    constructor(amount, date, category, description) {
        this.id = Date.now().toString();
        this.amount = parseFloat(amount);
        this.date = new Date(date).toISOString();
        this.category = category;
        this.description = description;
    }
}

class ExpenseManager {
    static instance;
    
    constructor() {
        if (ExpenseManager.instance) return ExpenseManager.instance;
        this.expenses = [];
        this.loadFromLocalStorage();
        ExpenseManager.instance = this;
    }

    addExpense(expense) {
        this.expenses.push(expense);
        this.saveToLocalStorage();
        this.dispatchEvent('expenseAdded');
    }

    updateExpense(id, newData) {
        const index = this.expenses.findIndex(e => e.id === id);
        if (index > -1) {
            this.expenses[index] = {...this.expenses[index], ...newData};
            this.saveToLocalStorage();
            this.dispatchEvent('expenseUpdated');
        }
    }

    deleteExpense(id) {
        this.expenses = this.expenses.filter(e => e.id !== id);
        this.saveToLocalStorage();
        this.dispatchEvent('expenseDeleted');
    }

    filterExpenses(filters) {
        return this.expenses.filter(expense => {
            const date = new Date(expense.date);
            const startDate = filters.startDate ? new Date(filters.startDate) : null;
            const endDate = filters.endDate ? new Date(filters.endDate) : null;
            
            return (!startDate || date >= startDate) &&
                   (!endDate || date <= endDate) &&
                   (!filters.categories.length || filters.categories.includes(expense.category));
        });
    }

    saveToLocalStorage() {
        localStorage.setItem('expenses', JSON.stringify(this.expenses));
    }

    loadFromLocalStorage() {
        this.expenses = JSON.parse(localStorage.getItem('expenses') || '[]');
    }

    dispatchEvent(eventName) {
        document.dispatchEvent(new CustomEvent(eventName));
    }
}

class BudgetTracker {
    constructor() {
        this.monthlyBudget = parseFloat(localStorage.getItem('monthlyBudget')) || 0;
    }

    calculateMonthlyTotal() {
        const now = new Date();
        return ExpenseManager.instance.expenses
            .filter(e => {
                const expenseDate = new Date(e.date);
                return expenseDate.getMonth() === now.getMonth() && 
                       expenseDate.getFullYear() === now.getFullYear();
            })
            .reduce((sum, e) => sum + e.amount, 0);
    }

    getBudgetStatus() {
        const total = this.calculateMonthlyTotal();
        return {
            total,
            remaining: this.monthlyBudget - total,
            percentage: (total / this.monthlyBudget * 100) || 0
        };
    }

    setMonthlyBudget(amount) {
        this.monthlyBudget = amount;
        localStorage.setItem('monthlyBudget', amount);
    }
}

class ChartRenderer {
    constructor() {
        this.chart = null;
        this.ctx = document.getElementById('chart').getContext('2d');
    }

    renderPieChart(data) {
        if (this.chart) this.chart.destroy();
        
        const categories = [...new Set(data.map(e => e.category))];
        const amounts = categories.map(cat => 
            data.filter(e => e.category === cat).reduce((sum, e) => sum + e.amount, 0)
        );

        this.chart = new Chart(this.ctx, {
            type: 'pie',
            data: {
                labels: categories,
                datasets: [{
                    data: amounts,
                    backgroundColor: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0']
                }]
            }
        });
    }

    renderBarChart(data) {
        if (this.chart) this.chart.destroy();

        const categories = [...new Set(data.map(e => e.category))];
        const amounts = categories.map(cat => 
            data.filter(e => e.category === cat).reduce((sum, e) => sum + e.amount, 0)
        );

        this.chart = new Chart(this.ctx, {
            type: 'bar',
            data: {
                labels: categories,
                datasets: [{
                    label: 'Expenses by Category',
                    data: amounts,
                    backgroundColor: '#2196F3'
                }]
            }
        });
    }

    updateChartType(type) {
        const data = ExpenseManager.instance.filterExpenses(currentFilters);
        if (type === 'pie') this.renderPieChart(data);
        else this.renderBarChart(data);
    }
}

class CSVHandler {
    static exportToCSV() {
        const expenses = ExpenseManager.instance.expenses;
        const csvContent = [
            ['ID', 'Amount', 'Date', 'Category', 'Description'],
            ...expenses.map(e => [e.id, e.amount, e.date, e.category, e.description])
        ].map(row => row.join(',')).join('\n');

        const blob = new Blob([csvContent], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'expenses.csv';
        a.click();
    }

    static importFromCSV(file) {
        // Implementation left for future extension
    }
}

// UI Controller
const expenseManager = new ExpenseManager();
const budgetTracker = new BudgetTracker();
const chartRenderer = new ChartRenderer();
let currentFilters = { startDate: '', endDate: '', categories: [] };

function updateUI() {
    updateExpenseList();
    updateCharts();
    updateBudgetDisplay();
}

function updateExpenseList() {
    const tbody = document.getElementById('expense-list');
    tbody.innerHTML = '';
    
    const filtered = expenseManager.filterExpenses(currentFilters);
    filtered.forEach(expense => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>$${expense.amount.toFixed(2)}</td>
            <td>${new Date(expense.date).toLocaleDateString()}</td>
            <td><span class="category-badge">${expense.category}</span></td>
            <td>${expense.description}</td>
            <td>
                <button class="edit" data-id="${expense.id}">Edit</button>
                <button class="delete" data-id="${expense.id}">Delete</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function updateCharts() {
    const filtered = expenseManager.filterExpenses(currentFilters);
    const activeChart = document.querySelector('.chart-toggle.active').dataset.type;
    chartRenderer.updateChartType(activeChart);
}

function updateBudgetDisplay() {
    const status = budgetTracker.getBudgetStatus();
    document.getElementById('monthly-budget').textContent = `$${budgetTracker.monthlyBudget.toFixed(2)}`;
    document.getElementById('current-total').textContent = `$${status.total.toFixed(2)}`;
    document.getElementById('remaining-budget').textContent = `$${status.remaining.toFixed(2)}`;
}

// Event Listeners
document.getElementById('add-expense').addEventListener('click', () => {
    document.getElementById('expense-modal').style.display = 'block';
});

document.querySelector('.cancel').addEventListener('click', () => {
    document.getElementById('expense-modal').style.display = 'none';
});

document.getElementById('expense-form').addEventListener('submit', e => {
    e.preventDefault();
    const amount = document.getElementById('amount').value;
    const date = document.getElementById('date').value;
    const category = document.getElementById('category').value;
    const description = document.getElementById('description').value;

    const expense = new Expense(amount, date, category, description);
    expenseManager.addExpense(expense);
    document.getElementById('expense-modal').style.display = 'none';
    e.target.reset();
});

document.addEventListener('expenseAdded', updateUI);
document.addEventListener('expenseUpdated', updateUI);
document.addEventListener('expenseDeleted', updateUI);

// Filter Handlers
document.getElementById('start-date').addEventListener('change', e => {
    currentFilters.startDate = e.target.value;
    updateUI();
});

document.getElementById('end-date').addEventListener('change', e => {
    currentFilters.endDate = e.target.value;
    updateUI();
});

document.getElementById('category-filter').addEventListener('change', e => {
    currentFilters.categories = Array.from(e.target.selectedOptions).map(o => o.value);
    updateUI();
});

// Initialization
document.querySelectorAll('.chart-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.chart-toggle').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        chartRenderer.updateChartType(btn.dataset.type);
    });
});

// Initial Load
updateUI();