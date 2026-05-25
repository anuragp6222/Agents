package Stream.Others;
import java.util.List;

public class SumOfNumberGreaterThan0 {
    public static void main(String[] args) {
        List<Integer> li = List.of(5, 15, 25, 3);
        int sum = li.stream().filter(n -> n>10).mapToInt(Integer::intValue).sum();
        System.out.println(sum);
    }
}
