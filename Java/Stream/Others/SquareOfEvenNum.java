package Stream.Others;
import java.util.List;
import java.util.stream.Collectors;

public class SquareOfEvenNum {
    public static void main(String[] args) {
        List<Integer> list = List.of(4, 5, 1, 2, 1, 4);

        List<Integer> collect = list.stream().filter(n -> n%2 ==0).map(n -> n*n).collect(Collectors.toList());
        System.out.println(collect);
    }
}
