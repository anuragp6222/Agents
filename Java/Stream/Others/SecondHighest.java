package Stream.Others;
import java.util.Comparator;
import java.util.List;


public class SecondHighest {
    public static void main(String[] args) {
        List<Integer> list = List.of(10, 20, 30, 40);

       int first = list.stream().sorted(Comparator.reverseOrder()).skip(1).findFirst().orElseThrow();
       System.out.println(first);
    }
}
