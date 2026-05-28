# Preamble ----------------------------------------------------------------

# Dependencies
if (!require('pacman')) install.packages('pacman')
pacman::p_load(
      tidyverse,
      hexSticker,
      ggplot2
    )

p <- ggplot(aes(x = mpg, y = wt), data = mtcars) + geom_point()
p <- p + theme_void() + theme_transparent()
sticker(subplot = "./figures/frog.png",
        s_x	= 1,
        s_y	= 0.7,
        s_width = 117/128 * 0.4,
        s_height = 0.4,
        package = "AutomationGeoGrid",
        p_size = 14,
        p_color = "cornsilk2",
        h_fill = "darkolivegreen",
        h_color = "cornsilk2",
        spotlight = TRUE,
        l_x	= 1,
        l_y = 1.25,
        l_width = 6,
        filename = "./figures/badge.png")
