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
            const response = await fetch('/api/employees');console.log('Fetching employees from API...');
            
            if (!response.ok) {
                throw new Error('Failed to fetch employees');
            }console.log('API Response Status:', response.status);
            
            const data = await response.json();
            allEmployees = data.employees;    const errorText = await response.text();
            onse:', errorText);
            // Extract departments for filterus} ${errorText}`);
            departments = new Set(allEmployees.map(emp => emp.department));
            populateDepartmentFilter();
            on();
            renderEmployees(allEmployees); data);
            loadingElement.classList.add('hidden');
            
            if (allEmployees.length === 0) {d from API');
                noRecordsElement.classList.remove('hidden');
            }
        } catch (error) {
            console.error('Error fetching employees:', error);
            loadingElement.textContent = 'Error loading data. Please try again later.';   
        }       // Extract departments for filter
    }        departments = new Set(allEmployees.map(emp => emp.department));
    
    function populateDepartmentFilter() {
        // Keep the first "All Departments" option
        departmentFilter.innerHTML = '<option value="">All Departments</option>';    loadingElement.classList.add('hidden');
        
        // Add department options sorted alphabetically
        [...departments].sort().forEach(department => {
            const option = document.createElement('option');List.remove('hidden');
            option.value = department;
            option.textContent = department;
            departmentFilter.appendChild(option); console.error('Error fetching employees:', error);
        });       loadingElement.textContent = `Error loading data: ${error.message}. Please try again later.`;
    }    }
    
    function renderEmployees(employees) {
        if (employees.length === 0) {
            noRecordsElement.classList.remove('hidden');s" option
            employeesBody.innerHTML = '';ilter.innerHTML = '<option value="">All Departments</option>';
            return;
        }// Add department options sorted alphabetically
        t => {
        noRecordsElement.classList.add('hidden');    const option = document.createElement('option');
        
        employeesBody.innerHTML = employees.map(emp => `on.textContent = department;
            <tr>tion);
                <td>${emp.employee_id}</td>
                <td>${emp.name}</td>
                <td>${emp.email}</td>
                <td>${emp.department}</td>
                <td>${emp.designation}</td>
                <td>${formatSalary(emp.salary)}</td>
                <td>${formatDate(emp.date_of_joining)}</td>yeesBody.innerHTML = '';
            </tr>
        `).join('');   }
    }    
    add('hidden');
    function formatSalary(salary) {
        return new Intl.NumberFormat('en-US', {L = employees.map(emp => `
            style: 'currency',
            currency: 'USD'employee_id}</td>
        }).format(salary);           <td>${emp.name}</td>
    }            <td>${emp.email}</td>
    nt}</td>
    function formatDate(dateStr) {/td>
        const date = new Date(dateStr);td>
        return date.toLocaleDateString('en-US', {Date(emp.date_of_joining)}</td>
            year: 'numeric',
            month: 'short',
            day: 'numeric'
        });
    }function formatSalary(salary) {
    rmat('en-US', {
    function filterEmployees() {
        const searchTerm = searchInput.value.toLowerCase();
        const selectedDepartment = departmentFilter.value;}).format(salary);
        
        const filtered = allEmployees.filter(emp => {
            const matchesSearch = 
                emp.employee_id.toLowerCase().includes(searchTerm) ||
                emp.name.toLowerCase().includes(searchTerm) ||
                emp.email.toLowerCase().includes(searchTerm) ||
                emp.department.toLowerCase().includes(searchTerm) ||
                emp.designation.toLowerCase().includes(searchTerm); 'numeric'
                
            const matchesDepartment = selectedDepartment === '' || emp.department === selectedDepartment;
            
            return matchesSearch && matchesDepartment;n filterEmployees() {
        });const searchTerm = searchInput.value.toLowerCase();
         departmentFilter.value;
        renderEmployees(filtered);   
    }    const filtered = allEmployees.filter(emp => {
    hesSearch = 
    // Event listenerschTerm) ||
    searchInput.addEventListener('input', filterEmployees);
    departmentFilter.addEventListener('change', filterEmployees);            emp.email.toLowerCase().includes(searchTerm) ||
    department.toLowerCase().includes(searchTerm) ||
    // Add refresh button handleresignation.toLowerCase().includes(searchTerm);
    if (refreshButton) {             
        refreshButton.addEventListener('click', function() {            const matchesDepartment = selectedDepartment === '' || emp.department === selectedDepartment;










});    fetchEmployees();    // Initial fetch        }        });            fetchEmployees();            noRecordsElement.classList.add('hidden');            loadingElement.classList.remove('hidden');            
            return matchesSearch && matchesDepartment;
        });
        
        renderEmployees(filtered);
    }
    
    // Event listeners
    searchInput.addEventListener('input', filterEmployees);
    departmentFilter.addEventListener('change', filterEmployees);
    
    // Initial fetch
    console.log('Initializing employees page...');
    fetchEmployees();
});
