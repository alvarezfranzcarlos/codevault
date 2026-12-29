import java.util.*;
import java.util.stream.Collectors;

public class EasyRemoveChar {
    public List<String> strStr(String input) {
        List<String> words = Arrays.stream(input.split("\\s"))
                .map(word -> word.replaceAll("[^a-zA-Z]", ""))
                .filter(word -> !word.isEmpty())
                .collect(Collectors.toList());

        return words;
    }

    public static void main(String[] args) {
        EasyRemoveChar easyRemoveChar = new EasyRemoveChar();

        List<String> result = easyRemoveChar.strStr("wesadbutsad!! .");
        System.out.println("words: " + result);
    }
}
