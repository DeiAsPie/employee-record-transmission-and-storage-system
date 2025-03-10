document.addEventListener('DOMContentLoaded', function() {
    const searchInput = document.getElementById('search-input');
    const departmentFilter = document.getElementById('department-filter');
    const employeesBody = document.getElementById('employees-body');
    const loadingElement = document.getElementById('loading');
    const noRecordsElement = document.getElementById('no-records');
    const refreshButton = document.getElementById('refresh-button');
    
    // Store all employees for filtering
    let allEmployees = [];
    // Store unique departments for filter dropdown
    let departments = new Set();
    
    // Fetch employee data
    async function fetchEmployees() {
        try {
            loadingElement.textContent = 'Loading data...';
            loadingElement.classList.remove('hidden');
            noRecordsElement.classList.add('hidden');
            
            console.log('Fetching employees from API...');
            const response = await fetch('/api/employees');
            console.log('API Response Status:', response.status);
            
            if (!response.ok) {
                const errorText = await response.text();
                console.error('API Error Response:', errorText);
                throw new Error(`Failed to fetch employees: ${response.status} ${errorText}`);
            }
            
            const data = await response.json();
            console.log('Employees data received:', data);
            
            if (!data || !data.employees) {
                throw new Error('Invalid data format received from API');
            }
            
            allEmployees = data.employees;
            console.log(`Received ${allEmployees.length} employees`);
            
            // Extract departments for filter
            departments = new Set(allEmployees.map(emp => emp.department));
            populateDepartmentFilter();
            
            renderEmployees(allEmployees);
            loadingElement.classList.add('hidden');
            
            if (allEmployees.length === 0) {
                console.log('No employee records found');
                noRecordsElement.classList.remove('hidden');
            }
        } catch (error) {
            console.error('Error fetching employees:', error);
            loadingElement.textContent = `Error loading data: ${error.message}. Please try again later.`;
            noRecordsElement.classList.remove('hidden');
        }
    }
    
    function populateDepartmentFilter() {
        // Keep the first "All Departments" option
        departmentFilter.innerHTML = '<option value="">All Departments</option>';
        
        // Add department options sorted alphabetically
        [...departments].sort().forEach(department => {
            const option = document.createElement('option');
            option.value = department;
            option.textContent = department;
            departmentFilter.appendChild(option);
        });
    }
    
    function renderEmployees(employees) {
        if (employees.length === 0) {
            noRecordsElement.classList.remove('hidden');
            employeesBody.innerHTML = '';
            return;
        }
        
        noRecordsElement.classList.add('hidden');
        
        employeesBody.innerHTML = employees.map(emp => `
            <tr>
                <td>${emp.employee_id}</td>
                <td>${emp.name}</td>
                <td>${emp.email}</td>
                <td>${emp.department}</td>
                <td>${emp.designation}</td>
                <td>${formatSalary(emp.salary)}</td>
                <td>${formatDate(emp.date_of_joining)}</td>
            </tr>
        `).join('');
    }
    
    function formatSalary(salary) {
        return new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: 'USD'
        }).format(salary);
    }
    
    function formatDate(dateStr) {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    }
    
    function filterEmployees() {
        const searchTerm = searchInput.value.toLowerCase();
        const selectedDepartment = departmentFilter.value;
        
        const filtered = allEmployees.filter(emp => {
            const matchesSearch = 
                emp.employee_id.toLowerCase().includes(searchTerm) ||
                emp.name.toLowerCase().includes(searchTerm) ||
                emp.email.toLowerCase().includes(searchTerm) ||
                emp.department.toLowerCase().includes(searchTerm) ||
                emp.designation.toLowerCase().includes(searchTerm);
                
            const matchesDepartment = selectedDepartment === '' || emp.department === selectedDepartment;
            
            return matchesSearch && matchesDepartment;
        });
        
        renderEmployees(filtered);
    }
    
    // Event listeners
    searchInput.addEventListener('input', filterEmployees);
    departmentFilter.addEventListener('change', filterEmployees);
    
    // Add refresh button handler
    if (refreshButton) {
        refreshButton.addEventListener('click', function() {
            loadingElement.classList.remove('hidden');
            noRecordsElement.classList.add('hidden');
            fetchEmployees();
        });
    }
    
    // Initial fetch
    console.log('Initializing employees page...');
    fetchEmployees();
});
