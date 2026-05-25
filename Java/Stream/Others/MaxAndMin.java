package Stream.Others;
import java.util.List;


public class MaxAndMin {
    public static void main(String[] args) {
        List<Integer> li = List.of(10, 25, 3, 99);

        int max = li.stream().max(Integer::compareTo).orElseThrow();

        int min = li.stream().min(Integer::compareTo).orElseThrow();

        System.out.println(min + ", " + max);
    }
}
