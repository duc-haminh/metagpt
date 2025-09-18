// script.js
class Expense {
    constructor(amount, date, category, description) {
        this.amount = amount;
        this.date = new Date(date);
        this.category = category;
        this.description = description;
    }

    getDetails() {
        return `${this.amount} - ${this.date.toLocaleDateString()} - ${this.category} - ${this.description}`;
    }
}

class ExpenseManager {
    constructor() {
        this.expenses = this.loadExpenses();
    }

    loadExpenses() {
        const expenses = localStorage.getItem('expenses');
        return expenses ? JSON.parse(expenses).map(exp => new Expense(exp.amount, exp.date, exp.category, exp.description)) : [];
    }

    saveExpenses() {
        localStorage.setItem('expenses', JSON.stringify(this.expenses));
    }

    addExpense(expense) {
        this.expenses.push(expense);
        this.saveExpenses();
    }

    getExpenses() {
        return this.expenses;
    }

    filterExpenses(criteria) {
        return this.expenses.filter(exp => {
            return (!criteria.category || exp.category.includes(criteria.category));
        });
    }

    calculateTotal() {
        return this.expenses.reduce((total, exp) => total + exp.amount, 0);
    }

    exportToCSV() {
        const csvRows = [
            ['Amount', 'Date', 'Category', 'Description'],
            ...this.expenses.map(exp => [exp.amount, exp.date.toLocaleDateString(), exp.category, exp.description])
        ];
        return csvRows.map(row => row.join(',')).join('\n');
    }
}

class UI {
    constructor(expenseManager) {
        this.expenseManager = expenseManager;
        this.expenseTableBody = document.querySelector('#expenseTable tbody');
        this.totalAmountDisplay = document.getElementById('totalAmount');
        this.expenseChart = document.getElementById('expenseChart').getContext('2d');
        this.setupEventListeners();
        this.renderExpenseTable(this.expenseManager.getExpenses());
        this.showTotal(this.expenseManager.calculateTotal());
        this.showVisualization(this.expenseManager.getExpenses());
    }

    renderExpenseTable(expenses) {
        this.expenseTableBody.innerHTML = '';
        expenses.forEach((exp, index) => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${exp.amount}</td>
                <td>${exp.date.toLocaleDateString()}</td>
                <td>${exp.category}</td>
                <td>${exp.description}</td>
                <td><button class="delete-button" data-index="${index}">Delete</button></td>
            `;
            this.expenseTableBody.appendChild(row);
        });
    }

    showTotal(total) {
        this.totalAmountDisplay.textContent = total;
    }

    showVisualization(expenses) {
        const categories = {};
        expenses.forEach(exp => {
            categories[exp.category] = (categories[exp.category] || 0) + exp.amount;
        });

        const labels = Object.keys(categories);
        const data = Object.values(categories);

        new Chart(this.expenseChart, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Expenses by Category',
                    data: data,
                    backgroundColor: 'rgba(75, 192, 192, 0.2)',
                    borderColor: 'rgba(75, 192, 192, 1)',
                    borderWidth: 1
                }]
            },
            options: {
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    setupEventListeners() {
        document.getElementById('expenseForm').addEventListener('submit', (e) => {
            e.preventDefault();
            const amount = parseFloat(document.getElementById('amount').value);
            const date = document.getElementById('date').value;
            const category = document.getElementById('category').value;
            const description = document.getElementById('description').value;

            const expense = new Expense(amount, date, category, description);
            this.expenseManager.addExpense(expense);
            this.renderExpenseTable(this.expenseManager.getExpenses());
            this.showTotal(this.expenseManager.calculateTotal());
            this.showVisualization(this.expenseManager.getExpenses());

            e.target.reset();
        });

        document.getElementById('filterButton').addEventListener('click', () => {
            const filterCategory = document.getElementById('filterCategory').value;
            const filteredExpenses = this.expenseManager.filterExpenses({ category: filterCategory });
            this.renderExpenseTable(filteredExpenses);
        });

        document.getElementById('expenseTable').addEventListener('click', (e) => {
            if (e.target.classList.contains('delete-button')) {
                const index = e.target.dataset.index;
                this.expenseManager.expenses.splice(index, 1);
                this.expenseManager.saveExpenses();
                this.renderExpenseTable(this.expenseManager.getExpenses());
                this.showTotal(this.expenseManager.calculateTotal());
                this.showVisualization(this.expenseManager.getExpenses());
            }
        });

        document.getElementById('exportButton').addEventListener('click', () => {
            const csvData = this.expenseManager.exportToCSV();
            const blob = new Blob([csvData], { type: 'text/csv;charset=utf-8;' });
            const link = document.createElement('a');
            link.href = URL.createObjectURL(blob);
            link.setAttribute('download', 'expenses.csv');
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        });
    }
}

const expenseManager = new ExpenseManager();
const ui = new UI(expenseManager);