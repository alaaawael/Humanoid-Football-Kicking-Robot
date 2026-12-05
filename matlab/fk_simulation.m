clc;
clear;
close all;

% Link lengths
L1 = 10;
L2 = 8;

figure;

for t = 1:100

    % Changing joint angles
    theta1 = deg2rad(20 + 10*sin(t/10));
    theta2 = deg2rad(30 + 15*sin(t/15));
    

    % Joint positions
    x0 = 0;
    y0 = 0;

    x1 = L1*cos(theta1);
    y1 = L1*sin(theta1);

    x2 = x1 + L2*cos(theta1 + theta2);
    y2 = y1 + L2*sin(theta1 + theta2);

    % Clear previous frame
    clf;

    % Draw thigh
    plot([x0 x1], [y0 y1], 'LineWidth', 4);

    hold on;

    % Draw shin
    plot([x1 x2], [y1 y2], 'LineWidth', 4);

    % Draw foot point
    plot(x2, y2, 'ro', ...
        'MarkerSize', 10, ...
        'MarkerFaceColor', 'r');

    % Figure settings
    grid on;
    axis equal;

    axis([-20 20 -20 20]);

    xlabel('X Position');
    ylabel('Y Position');

    title('Humanoid Robot Walking Motion');

    legend('Thigh', 'Shin', 'Foot');

    pause(0.1);

end