import sys; sys.argv=['x','still']
exec(open('render.py').read().split("if __name__ == '__main__':")[0])
img = night_bg(0)
img.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 90)))
word_layer(img, [['Кого', 'ще', 'намери'], ['клиентът'], ['в', '22:14?']], [[0, 0, 0], [0], [0, 0]], 0, 720, F('InterDisplay-ExtraBold.otf', 108), 100, box_line=2, center=True)
fade_text(img, 'Ако нямате сайт – конкурента Ви.', F('Inter-SemiBold.otf', 44), 0, 1180, 100, 0, center=True)
img.convert('RGB').save('cover.jpg', quality=93)
