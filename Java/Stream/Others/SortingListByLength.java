package Stream.Others;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;

public class SortingListByLength {
    public static void main(String[] args) {
        List<String> list = Arrays.asList("Java", "Python", "C", "JavaScript");

        // List<String> list2 = list.stream().sorted((a,b) -> a.length()- b.length()).toList();

        List<String> list2 = list.stream().sorted(Comparator.comparingInt(String:: length)).toList();
        System.out.println(list2);


    }

    
    
}
