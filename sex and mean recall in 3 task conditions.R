library(dplyr)
library(ggplot2)
library(tidyr)

# 1. Load Data
df <- read.csv("C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Final_Model_Data.csv")

# 2. Pre-process Labels
# Ensure Task_ID is labeled correctly for the plot
df$Task <- factor(df$Task_ID, 
                  levels = c(-1, 0, 1), 
                  labels = c("No Task", "Size", "Animacy"))

# 3. Aggregate by Subject FIRST
# This calculates each person's unique average recall score per task
subject_means <- df %>%
  group_by(Subject_ID, Sex, Task) %>%
  summarise(P_Recall = mean(Recalled, na.rm = TRUE), .groups = "drop")

# 4. Calculate Group Statistics
# Now we calculate the variation BETWEEN those subjects
group_stats <- subject_means %>%
  group_by(Sex, Task) %>%
  summarise(
    N_Subjects = n(),
    Mean_P_Recall = mean(P_Recall),
    SD = sd(P_Recall),
    SE = sd(P_Recall) / sqrt(n()),
    .groups = "drop"
  )

# 5. Display Table
print(group_stats)

# 6. Visualization (Mean with Standard Error Bars)
ggplot(group_stats, aes(x = Task, y = Mean_P_Recall, fill = Sex)) +
  geom_bar(stat = "identity", position = position_dodge(0.9), alpha = 0.7) +
  geom_errorbar(aes(ymin = Mean_P_Recall - SE, ymax = Mean_P_Recall + SE),
                width = 0.2, position = position_dodge(0.9)) +
  labs(title = "Mean Subject Recall by Sex and Task Condition",
       subtitle = "Error bars represent Standard Error (Inter-subject variation)",
       y = "Mean P(Recall)",
       x = "Encoding Task") +
  theme_minimal() +
  scale_fill_brewer(palette = "Set1")

# 7. Save results
write.csv(group_stats, "C:/Users/aalfi/OneDrive/Documents/Dissertation/Analysis_Results/Subject_Recall_Stats.csv", row.names = FALSE)