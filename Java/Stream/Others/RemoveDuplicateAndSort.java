package Stream.Others;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

public class RemoveDuplicateAndSort {
    public static void main(String[] args) {
        List<Integer> list = List.of(3,1,2,3,4,1);

        List<Integer> collect = list.stream().collect(Collectors.groupingBy(n -> n,
            LinkedHashMap::new,
            Collectors.counting()
         )).entrySet().stream().filter(e -> e.getValue() == 1).map(Map.Entry::getKey).collect(Collectors.toList());
         System.out.println(collect);
    }
}
