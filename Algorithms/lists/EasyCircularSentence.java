public class EasyCircularSentence {

    public boolean isCircularSentence(String sentence) {
        String[] words = sentence.split(" ");

        char firstLetter = words[0].charAt(0);
        char lastLetter = words[words.length - 1].charAt(words[words.length - 1].length() - 1);

        if (lastLetter != firstLetter) {
            return false;
        }

        for (int i = 0; i < words.length - 1; i++) {
            lastLetter = words[i].charAt(words[i].length() - 1);
            firstLetter = words[i + 1].charAt(0);

            if (lastLetter != firstLetter) {
                return false;
            }
        }

        return true;
    }

    public static void main(String[] args) {
        EasyCircularSentence easyCircularSentence = new EasyCircularSentence();
        boolean response = easyCircularSentence.isCircularSentence("leetcode exercises sound delightful");
        System.out.println(response);
    }
}
