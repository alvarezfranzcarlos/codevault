import java.util.List;
import java.util.Set;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.stream.Collectors;

public class RemoveDuplicates {
    public int[] removeDup(int[] array) {

        int n = array.length;
        Boolean isDuplicate;
        int uniqCount = 0;
        int[] temp = new int[n];

        for (int i = 0; i < n; i++) {
            isDuplicate = false;
            for (int j = 0; j < uniqCount; j++) {
                if (array[i] == temp[j]) {
                    isDuplicate = true;
                    break;
                }
            }

            if (!isDuplicate) {
                temp[uniqCount] = array[i];
                uniqCount++;
            }

        }
        return Arrays.copyOf(temp, uniqCount);

    }

    public int[] removeDupL(int[] array) {

        int[] uniqueArray = Arrays.stream(array) // Convierte el array en un Stream
                .distinct() // Elimina los duplicados
                .toArray(); // Convierte el resultado de nuevo a array

        return uniqueArray;
    }

    public static void main(String[] args) {
        RemoveDuplicates remover = new RemoveDuplicates();
        int[] intArr = { 6, 1, 5, 3, 1, 4, 2, 8, 5, 6 };
        int[] result = remover.removeDup(intArr);
        System.out.println("Arrays: " + Arrays.toString(result));

        int[] resultL = remover.removeDupL(intArr);
        System.out.println("Lambda: " + Arrays.toString(resultL));
    }
}
