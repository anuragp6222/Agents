package Stream.Employee;

import java.time.LocalDate;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;

public class StreamPractice2 {
    
    public static void main(String[] args) {
        List<Employee> employees = List.of(

        new Employee(101, "Amit Sharma", 28, "Male", "IT", 55000, LocalDate.of(2021, 3, 12)),
        new Employee(102, "Priya Verma", 32, "Female", "HR", 48000, LocalDate.of(2019, 7, 19)),
        new Employee(103, "Rahul Singh", 26, "Male", "Finance", 52000, LocalDate.of(2022, 1, 10)),
        new Employee(104, "Sneha Kapoor", 29, "Female", "IT", 60000, LocalDate.of(2018, 11, 5)),
        new Employee(105, "Arjun Mehta", 35, "Male", "Sales", 45000, LocalDate.of(2017, 5, 25)),
        new Employee(106, "Neha Reddy", 30, "Female", "HR", 47000, LocalDate.of(2020, 9, 15)),
        new Employee(107, "Vikram Rao", 41, "Male", "Management", 90000, LocalDate.of(2015, 6, 1)),
        new Employee(108, "Anjali Desai", 24, "Female", "IT", 50000, LocalDate.of(2023, 2, 18)),
        new Employee(109, "Karan Malhotra", 27, "Male", "Finance", 51000, LocalDate.of(2021, 8, 30)),
        new Employee(110, "Pooja Nair", 33, "Female", "Sales", 46000, LocalDate.of(2019, 4, 11)),
        new Employee(111, "Rohit Jain", 45, "Male", "Management", 95000, LocalDate.of(2012, 12, 20)),
        new Employee(112, "Simran Kaur", 31, "Female", "IT", 62000, LocalDate.of(2016, 10, 8)),
        new Employee(113, "Aditya Roy", 23, "Male", "IT", 48000, LocalDate.of(2023, 6, 1)),
        new Employee(114, "Meera Iyer", 38, "Female", "Finance", 70000, LocalDate.of(2014, 3, 14)),
        new Employee(115, "Nikhil Gupta", 29, "Male", "Sales", 43000, LocalDate.of(2020, 1, 9))
);

    List<Integer> numbers = List.of(5, 12, 3, 19, 7, 25, 4);

            
        //Q1. Given a list of integers, find the maximum element using reduce().
        int max = numbers.stream().reduce((a,b)-> a>b?a:b).get();
        
        System.out.println(max);
        //Q2. Given a list of integers, find the sum of all odd numbers.
        
        int sumOfOdd = numbers.stream().filter(n -> n%2 !=0 ).reduce(0, Integer::sum);
        System.out.println(sumOfOdd);
        
        //Q3. Given a list of strings, count how many strings have length greater than 5.
        List<String> str = Arrays.asList("apple","banana", "mango","pineapple","grapes","watermelon");
        
        long num = str.stream().filter(s -> s.length()>5).count();
        
        System.out.println(num);
        
        //Q4. Given a list of strings, find the string with minimum length.

        String minLenString = str.stream().min((a,b) -> a.length() - b.length()).get();
        
        System.out.println(minLenString);
        
        //Q5. Given a list of integers, return a list containing square of each number.

        List<Integer> squares = numbers.stream().map(n -> n * n).collect(Collectors.toList());
        System.out.println(squares);
        
        
        //Q6. Given a list of integers, remove duplicates and preserve insertion order.
       List<Integer> result=  numbers.stream().distinct().toList();
       System.out.println(result);
       
       //Q7. Given a list of strings, sort them alphabetically ignoring case.
        List<String> sorted = str.stream().sorted(String.CASE_INSENSITIVE_ORDER).collect(Collectors.toList());
        // str().sort((a,b) -> a.compareToIgnoreCase(b))
        System.out.println(sorted);
        
        //Q8. Given a list of integers, find the third smallest element.
        
        //   int thirdSmallest =  numbers.stream().distict().sorted().skip(2).findFirst().orElseThrow();
    
      int result2 =  numbers.stream().sorted().skip(2).findFirst().orElseThrow();
      System.out.println(result2);
      
      //Q9. Given a list of strings, group them by their first character.
       Map<Character, List<String>> group =  str.stream().collect(Collectors.groupingBy(s -> s.charAt(0)));
       System.out.println(group);
       
       //Q10. Given a list of strings, find the total number of characters across all strings.
    
        int totChar = str.stream().mapToInt(String::length).sum();
        System.out.println(totChar);
    
        //Q11. Given a list of integers, find the product of all elements.
       int prod =  numbers.stream().reduce(1, (a,b) -> a *b);
       System.out.println(prod);
       
       //Q12. Given a list of strings, filter out blank or empty strings.
       List<String> result1 =  str.stream().filter(s-> !s.isBlank).collect(Collectors.toList());
       
       //Q13. Given a list of integers, check whether the list contains at least one prime number.
    boolean hasPrime = numbers.stream().anyMatch(n -> {
        if(n <= 1) return false;
        for(int i = 2; i<= Math.sqrt(n); i++)
            if(n %i == 0) return false;
        return true;
    });
    System.out.println(hasPrime);
        
        //Q14. Given a list of strings, convert them into a Map where key is string and value is its length.

    Map<String, Integer> result1 = str.stream().collect(Collectors.toMap(s -> s, s -> s.length()));
    
    System.out.println(result1);
    
        //Q15. Given a list of integers, find the difference between max and min values.

        int min = numbers.stream().min(Integer::compare).get();
        int max1 = numbers.stream().max(Integer::compare).get();
        
        int difference = max1 -  min;
        System.out.println(difference);
        
        //Q16. Given a list of strings, find the first string starting with the letter 'A'.
        Optional<String> result1 = str.stream().filter(s-> s.startsWith("A")).findFirst();
        //str.stream().filter(s-> s.toUpperCase().startsWith("A")).findFirst();
        
        //Q17. Given a list of integers, sort them in descending order without using Comparator.reverseOrder().
        
       // numbers.stream().sorted(Comparator.reverseOrder()).toList();
       
       List<Integer> result4 = numbers.stream().sorted((a,b) -> b.compareTo(a)).toList();
       
       //Q18. Given a list of strings, group them by length and count how many strings per length.
        
       Map<Integer, long> result =  str.stream().collect(Collectors.groupingBy(s-> s.length(), Collectors.counting()));
        
        //Q19. Given a list of integers, return a list of distinct numbers multiplied by 10.
        List<Integer> result = numbers.stream().distinct().map(n -> n *10).toList();
        
        //Q20. Given a list of strings, find the longest string using reduce().
        Optional<String> longest = str.stream().reduce((a,b) -> a.length() > b.length() ? a:b);
        
        //Q21. Given a list of integers, partition the list into multiples of 3 and non-multiples of 3.
        
        Map<Boolean, List<Integer>> result5 =  numbers.stream().collect(Collectors.partitioningBy(n -> n %3 == 0));
        
        //Q22. Given a list of employees, find the total salary paid.
        emp.stream().mapToInt(Employee::getSalary).sum();
        
        //Q23. Given a list of employees, group employees by gender and count them.
        emp.stream().collect(Collectors.groupingBy(Employee::getGender,Collectors.counting()));
        
        //Q24. Given a list of employees, find the employee with the lowest salary.
        Optional<Employee> lowestSalary =emp.stream().min(Comparator.comparingInt(Employee::g3etSalary));
        
        //Q25. Given a list of employees, get a list of employee names sorted by salary.
        emp.stream().sorted(Comparator.comparingInt(Employee::getSalary)).map(Employee::getName).toList();
        
        //Q26. Given a list of employees, check if any employee belongs to HR department.
        boolean isHRPresent = emp.stream().anyMatch( e -> "HR".equals(e.getDepartment()));
        //emp.stream.filter(e -> "HR".equals(e.getDepartment())).toList();
        
        //Q27. Given a list of employees, check if all employees have salary greater than 10,000.

       boolean allAbove10k =  emp.stream().allMatch( e -> e.getSalary() > 10000);
       
       //Q28. Given a list of employees, find the average salary of all employees.
       Double avgSalary =  emp.stream().collect(Collectors.averagingInt(Employee::getSalary));
       
       //Q29. Given a list of employees, group them by department and list only employee names.
        Map<String, List<String>> result = emp.stream().collect(Collectors.groupingBy(Employee::getDepartment, Collectors.mapping(Employee::getName, Collectors.toList())));
        
        
        //Q30. Given a list of employees, find the department with maximum employees.
       Optional<Map.Entry<Srting Long>> result =  emp.stream().collect(Collectors.groupingBy(Employee::getDepartment, Collectors.counting())).entrySet().stream().max(Map.Entry.comparingByValue());
       
       //Q31. Given a list of strings, find strings that contain only alphabets.
       List<String> result6 =  str.stream().filter(s -> s.matches("[a-zA-Z]+")).collect(Collectors.toList());
       
       //Q32. Given a list of integers, return a list containing only numbers greater than the average.
       double avg =  numbers.stream().mapToInt(Integer::intValue).avarage().orElse(0);
      List<Integer> result =  numbers.stream().filter(n -> n> avg).toList();
      
      //Q33. Given a list of integers, find the first even number greater than 10.
        numbers.stream().filter(n -> n % 2==0).filter(n -> n>10).findFirst();
        //numbers.stream().filter(n -> n % 2==0 && n >10).findFirst();
        
        //Q34. Given a list of strings, find the number of distinct characters across all strings.
        str.stream().flatMaptoInt(String::chars).distict().count();
        
        //Q35. Given a list of strings, sort them by length first and then alphabetically.
        List<String> result8= str.stream().sorted(Coparator.comparingInt(String::length).thenComparing(String::compareTo)).toList();
        
        //Q36. Given a list of integers, calculate summary statistics (count, sum, min, max, average).
       IntSummaryStatics stats =  numbers.stream().collect(Collector.summarizingInt(Integer::intValue));
       
       //numbers.stream().mapToInt(Integer::intValue).summaryStatistics();
       
       //Q37. Given a list of strings, find the string with the maximum number of vowels.
        
        str.stream().max(Collectors.comparingInt(MaxVowelCount::countVowel));
        
        /* 
        private static int countVowels(String s){
            return (int) s.toLowerCase().chars().filter(c -> "aeiou".indexOf(c) != -1).count();
        }
        */
        //Q38. Given a list of integers, check whether the list is already sorted.
         boolean isSorted = IntStream().range(0, numbers.size() -1).allMatch(i -> numbers.get(i) <= numbers.get(i+1));
         
         //Q39. Given a list of employees, find the highest paid employee in each department.
       
       emp.stream().collect(Collectors.groupingBy(Employee::getDepartment, Collectors.maxBy(Comparator.comparingInt(Employee::getSalary))));
       
       //Q40. Given a list of employees, get a Map of department → average salary.

        //Map<Department, averageSalary>
        emp.stream().collect(Collectors.groupingBy(Employee::getDepartment, Collectors.averagingInt(Employee::getSalary)));
        
        //Map<Department, Salary>
        emp.stream().collect(Collectors.toMap(Employee::getDepartment, Employee::getSalary));
        
        emp.stream().map(e -> Map.entry(e.getDepartment(), getSalary())).toList();
        
        //Q41. Given a list of strings, remove duplicates and concatenate them into a single string.
        
        str.stream().distinct().collect(Collectors.joining());
        
        str.stream.distict().reduce("", String::concat);
        
        //Q42. Given a list of integers, find the sum of cubes of odd numbers.
        
        numbers.stream().filter(n -> n % 2 != 0).mapToInt(n -> n*n * n).sum();
        
        
        numbers.stream().filter(n -> n%2 != 0).mapToInt(n  -> n * n * n).reduce(0, Integer::sum);
        
        //Q43. Given a list of strings, find all strings that end with a digit.
        
        str.stream().filter(s-> s.matches(".*\\d$")).toList();
        
        str.stream().filter(s -> !s.isEmpty() && Character.isDigit(s.charAt(S.length()-1))).toList();
        
        //Q44. Given a list of integers, find the middle element (assume odd size list).
        numbers.stream().skip(number.size()/2).findFirst();
        
        //Q45. Given a list of employees, find the oldest employee.
        emp.stream().max(Comparator.comparingInt(Employee::getAge));
        
        //Q46. Given a list of strings, group them into palindromes and non-palindromes.
        str.stream().collect(Collectors.partitioningBy(s -> isPalindrome(s)));

        
        /*
        private Static boolean isPalindrome(String s){
            return s.equals(new StringBuilder(s).reverse().toString());
        */
        
        str.stream().collect(Collectors.partitioningBy(s -> s.equals(new StringBuilder(s).reverse().toString())));
        }
        
        //Q47. Given a list of integers, find the top 5 smallest numbers.
        
        numbers.stream().distinct().sorted().limit(5).toList();
        
        // Q49. Given a list of strings, find the string with maximum distinct characters.

        str.stream().max(Comparator.comparingInt(s ->(int) s.chars().distinct().count()));
        
        
  

    }


    

}
