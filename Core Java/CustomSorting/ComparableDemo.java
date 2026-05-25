package CustomSorting;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class ComparableDemo {
 public static void main(String[] args) {
    List<Person> li = new ArrayList<>();
    li.add(new Person("Anurag", 23));
    li.add(new Person("Ram", 25));
    li.add(new Person("Shyam", 21));

    Collections.sort(li);
    System.out.println(li);
 }
    
}
